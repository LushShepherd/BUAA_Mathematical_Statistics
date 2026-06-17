from pathlib import Path

import numpy as np
import pandas as pd


SEED = 20260616
FEATURES = [
    "frequency_hz",
    "attack_angle_deg",
    "chord_length_m",
    "free_stream_velocity_ms",
    "suction_side_displacement_thickness_m",
]
TARGET = "scaled_sound_pressure_db"


def soft_threshold(value: float, penalty: float) -> float:
    if value > penalty:
        return value - penalty
    if value < -penalty:
        return value + penalty
    return 0.0


def fit_lasso_coordinate_descent(X: np.ndarray, y: np.ndarray, alpha: float,
                                 max_iter: int = 10000, tol: float = 1e-8):
    n_samples, n_features = X.shape
    beta = np.zeros(n_features)
    y_mean = float(y.mean())
    centered_y = y - y_mean
    residual = centered_y.copy()
    column_norm = (X * X).mean(axis=0)
    column_norm[column_norm == 0.0] = 1.0

    for iteration in range(1, max_iter + 1):
        old_beta = beta.copy()
        for j in range(n_features):
            residual += X[:, j] * beta[j]
            rho = float(np.dot(X[:, j], residual) / n_samples)
            beta[j] = soft_threshold(rho, alpha) / column_norm[j]
            residual -= X[:, j] * beta[j]

        if np.max(np.abs(beta - old_beta)) < tol:
            break

    return beta, y_mean, iteration


def predict_from_standardized(X_raw: np.ndarray, mean: np.ndarray, scale: np.ndarray,
                              beta: np.ndarray, intercept_center: float) -> np.ndarray:
    X_std = (X_raw - mean) / scale
    return intercept_center + X_std @ beta


def regression_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    residual = y_true - y_pred
    mse = float(np.mean(residual ** 2))
    mae = float(np.mean(np.abs(residual)))
    ss_res = float(np.sum(residual ** 2))
    ss_tot = float(np.sum((y_true - y_true.mean()) ** 2))
    return {
        "rmse": float(np.sqrt(mse)),
        "mae": mae,
        "r2": 1.0 - ss_res / ss_tot,
    }


def kfold_indices(n_samples: int, n_folds: int, rng: np.random.Generator):
    shuffled = rng.permutation(n_samples)
    fold_sizes = np.full(n_folds, n_samples // n_folds)
    fold_sizes[: n_samples % n_folds] += 1
    start = 0
    for fold_size in fold_sizes:
        stop = start + fold_size
        valid_idx = shuffled[start:stop]
        train_idx = np.setdiff1d(shuffled, valid_idx, assume_unique=False)
        yield train_idx, valid_idx
        start = stop


def cross_validate_alpha(X: np.ndarray, y: np.ndarray, alpha_grid: np.ndarray,
                         n_folds: int = 5) -> pd.DataFrame:
    rows = []
    rng = np.random.default_rng(SEED + 7)
    folds = list(kfold_indices(len(y), n_folds, rng))
    for alpha in alpha_grid:
        fold_rmse = []
        fold_mae = []
        for train_idx, valid_idx in folds:
            X_train_raw, X_valid_raw = X[train_idx], X[valid_idx]
            y_train, y_valid = y[train_idx], y[valid_idx]

            mean = X_train_raw.mean(axis=0)
            scale = X_train_raw.std(axis=0, ddof=0)
            scale[scale == 0.0] = 1.0
            X_train = (X_train_raw - mean) / scale

            beta, center, _ = fit_lasso_coordinate_descent(X_train, y_train, alpha)
            y_hat = predict_from_standardized(X_valid_raw, mean, scale, beta, center)
            metrics = regression_metrics(y_valid, y_hat)
            fold_rmse.append(metrics["rmse"])
            fold_mae.append(metrics["mae"])

        rows.append({
            "alpha": alpha,
            "cv_rmse_mean": float(np.mean(fold_rmse)),
            "cv_rmse_std": float(np.std(fold_rmse, ddof=1)),
            "cv_mae_mean": float(np.mean(fold_mae)),
        })
    return pd.DataFrame(rows)


def main() -> None:
    base_dir = Path(__file__).resolve().parents[1]
    data_path = base_dir / "data" / "airfoil_lasso.csv"
    results_dir = base_dir / "results"
    results_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(data_path)
    X = df[FEATURES].to_numpy(dtype=float)
    y = df[TARGET].to_numpy(dtype=float)

    rng = np.random.default_rng(SEED)
    indices = rng.permutation(len(df))
    train_size = int(round(0.8 * len(df)))
    train_idx = indices[:train_size]
    test_idx = indices[train_size:]

    X_train_raw, X_test_raw = X[train_idx], X[test_idx]
    y_train, y_test = y[train_idx], y[test_idx]
    train_ids = df.iloc[train_idx]["sample_id"].to_numpy()
    test_ids = df.iloc[test_idx]["sample_id"].to_numpy()

    alpha_grid = np.geomspace(0.001, 2.5, 45)
    cv_table = cross_validate_alpha(X_train_raw, y_train, alpha_grid, n_folds=5)
    best_row = cv_table.sort_values(["cv_rmse_mean", "alpha"]).iloc[0]
    best_alpha = float(best_row["alpha"])

    mean = X_train_raw.mean(axis=0)
    scale = X_train_raw.std(axis=0, ddof=0)
    scale[scale == 0.0] = 1.0
    X_train = (X_train_raw - mean) / scale

    beta_std, center, iterations = fit_lasso_coordinate_descent(X_train, y_train, best_alpha)
    y_train_pred = predict_from_standardized(X_train_raw, mean, scale, beta_std, center)
    y_test_pred = predict_from_standardized(X_test_raw, mean, scale, beta_std, center)

    beta_original = beta_std / scale
    intercept_original = float(center - np.sum(beta_std * mean / scale))

    metrics_rows = []
    for split, truth, pred in [
        ("train", y_train, y_train_pred),
        ("test", y_test, y_test_pred),
    ]:
        metric = regression_metrics(truth, pred)
        metric.update({"split": split, "alpha": best_alpha, "iterations": iterations})
        metrics_rows.append(metric)

    coef_table = pd.DataFrame({
        "feature": FEATURES,
        "coefficient_standardized": beta_std,
        "coefficient_original_scale": beta_original,
        "selected_by_lasso": np.abs(beta_std) > 1e-10,
    })
    coef_table = pd.concat([
        pd.DataFrame({
            "feature": ["intercept"],
            "coefficient_standardized": [center],
            "coefficient_original_scale": [intercept_original],
            "selected_by_lasso": [True],
        }),
        coef_table,
    ], ignore_index=True)

    prediction_table = pd.concat([
        pd.DataFrame({
            "sample_id": train_ids,
            "split": "train",
            "actual_db": y_train,
            "predicted_db": y_train_pred,
            "residual_db": y_train - y_train_pred,
        }),
        pd.DataFrame({
            "sample_id": test_ids,
            "split": "test",
            "actual_db": y_test,
            "predicted_db": y_test_pred,
            "residual_db": y_test - y_test_pred,
        }),
    ], ignore_index=True)

    cv_table.to_csv(results_dir / "cv_lasso.csv", index=False)
    pd.DataFrame(metrics_rows).to_csv(results_dir / "metrics_lasso.csv", index=False)
    coef_table.to_csv(results_dir / "coefficients_lasso.csv", index=False)
    prediction_table.to_csv(results_dir / "predictions_lasso.csv", index=False)

    print("Lasso regression completed")
    print(f"data: {data_path}")
    print(f"best_alpha: {best_alpha:.6f}")
    print(pd.DataFrame(metrics_rows).to_string(index=False))
    print(coef_table.to_string(index=False))


if __name__ == "__main__":
    main()
