clear; clc;

seed = 20260616;
rng(seed);

baseDir = fileparts(fileparts(mfilename('fullpath')));
dataPath = fullfile(baseDir, 'data', 'airfoil_logistic.csv');
resultsDir = fullfile(baseDir, 'results');
if ~exist(resultsDir, 'dir')
    mkdir(resultsDir);
end

T = readtable(dataPath);
featureNames = {
    'frequency_hz', ...
    'attack_angle_deg', ...
    'chord_length_m', ...
    'free_stream_velocity_ms', ...
    'suction_side_displacement_thickness_m' ...
};

X = T{:, featureNames};
y = T.high_noise;
n = size(X, 1);

idx = randperm(n);
trainSize = round(0.8 * n);
trainIdx = idx(1:trainSize);
testIdx = idx(trainSize + 1:end);

XTrainRaw = X(trainIdx, :);
XTestRaw = X(testIdx, :);
yTrain = y(trainIdx);
yTest = y(testIdx);

mu = mean(XTrainRaw, 1);
sigma = std(XTrainRaw, 0, 1);
sigma(sigma == 0) = 1;
XTrain = (XTrainRaw - mu) ./ sigma;
XTest = (XTestRaw - mu) ./ sigma;

lambda = 1e-4;
maxIter = 100;
tol = 1e-8;
[beta, iter] = fitLogisticNewton(XTrain, yTrain, lambda, maxIter, tol);

pTrain = predictLogistic(XTrain, beta);
pTest = predictLogistic(XTest, beta);

trainMetrics = classificationMetrics(yTrain, pTrain, 0.5);
testMetrics = classificationMetrics(yTest, pTest, 0.5);

metrics = table( ...
    ["train"; "test"], ...
    [trainMetrics.accuracy; testMetrics.accuracy], ...
    [trainMetrics.precision; testMetrics.precision], ...
    [trainMetrics.recall; testMetrics.recall], ...
    [trainMetrics.specificity; testMetrics.specificity], ...
    [trainMetrics.f1; testMetrics.f1], ...
    [trainMetrics.auc; testMetrics.auc], ...
    [trainMetrics.tp; testMetrics.tp], ...
    [trainMetrics.fp; testMetrics.fp], ...
    [trainMetrics.tn; testMetrics.tn], ...
    [trainMetrics.fn; testMetrics.fn], ...
    repmat(lambda, 2, 1), ...
    repmat(iter, 2, 1), ...
    'VariableNames', {'split','accuracy','precision','recall','specificity','f1','auc','tp','fp','tn','fn','lambda','iterations'} ...
);

coefNames = ["intercept"; string(featureNames(:))];
coefStandardized = beta;
coefOriginal = zeros(size(beta));
coefOriginal(2:end) = beta(2:end) ./ sigma';
coefOriginal(1) = beta(1) - sum(beta(2:end) .* (mu' ./ sigma'));
coefficients = table(coefNames, coefStandardized, coefOriginal, ...
    'VariableNames', {'term','coefficient_standardized','coefficient_original_scale'});

predictions = table( ...
    [T.sample_id(trainIdx); T.sample_id(testIdx)], ...
    [repmat("train", numel(trainIdx), 1); repmat("test", numel(testIdx), 1)], ...
    [yTrain; yTest], ...
    [pTrain; pTest], ...
    [[pTrain; pTest] >= 0.5], ...
    'VariableNames', {'sample_id','split','actual_high_noise','predicted_probability','predicted_high_noise'} ...
);

writetable(metrics, fullfile(resultsDir, 'metrics_logistic.csv'));
writetable(coefficients, fullfile(resultsDir, 'coefficients_logistic.csv'));
writetable(predictions, fullfile(resultsDir, 'predictions_logistic.csv'));

disp('Logistic regression completed');
disp(metrics);
disp(coefficients);

function [beta, iter] = fitLogisticNewton(X, y, lambda, maxIter, tol)
    [n, p] = size(X);
    Xb = [ones(n, 1), X];
    beta = zeros(p + 1, 1);
    ridge = diag([0; ones(p, 1)]);

    for iter = 1:maxIter
        eta = Xb * beta;
        probability = sigmoidStable(eta);
        weight = probability .* (1 - probability);
        gradient = (Xb' * (probability - y)) / n + lambda * ridge * beta;
        weightedX = Xb .* weight;
        hessian = (Xb' * weightedX) / n + lambda * ridge + 1e-10 * eye(p + 1);
        step = hessian \ gradient;
        beta = beta - step;
        if norm(step, 2) < tol
            break;
        end
    end
end

function probability = predictLogistic(X, beta)
    Xb = [ones(size(X, 1), 1), X];
    probability = sigmoidStable(Xb * beta);
end

function probability = sigmoidStable(eta)
    probability = zeros(size(eta));
    pos = eta >= 0;
    probability(pos) = 1 ./ (1 + exp(-eta(pos)));
    expEta = exp(eta(~pos));
    probability(~pos) = expEta ./ (1 + expEta);
end

function metrics = classificationMetrics(yTrue, score, threshold)
    yPred = score >= threshold;
    tp = sum((yPred == 1) & (yTrue == 1));
    fp = sum((yPred == 1) & (yTrue == 0));
    tn = sum((yPred == 0) & (yTrue == 0));
    fn = sum((yPred == 0) & (yTrue == 1));

    accuracy = (tp + tn) / numel(yTrue);
    precision = safeDivide(tp, tp + fp);
    recall = safeDivide(tp, tp + fn);
    specificity = safeDivide(tn, tn + fp);
    f1 = safeDivide(2 * precision * recall, precision + recall);
    auc = rocAuc(score, yTrue);

    metrics = struct('accuracy', accuracy, 'precision', precision, ...
        'recall', recall, 'specificity', specificity, 'f1', f1, ...
        'auc', auc, 'tp', tp, 'fp', fp, 'tn', tn, 'fn', fn);
end

function value = safeDivide(numerator, denominator)
    if denominator == 0
        value = NaN;
    else
        value = numerator / denominator;
    end
end

function auc = rocAuc(score, yTrue)
    yTrue = yTrue(:);
    score = score(:);
    nPos = sum(yTrue == 1);
    nNeg = sum(yTrue == 0);
    [~, order] = sort(score, 'ascend');
    ranks = zeros(size(score));
    ranks(order) = 1:numel(score);
    auc = (sum(ranks(yTrue == 1)) - nPos * (nPos + 1) / 2) / (nPos * nNeg);
end
