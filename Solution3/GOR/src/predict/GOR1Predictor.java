package predict;

import common.*;
import common.Enums.AminoAcid;
import common.Enums.SecStructure;
import common.SequenceData.PredictedProteinRecord;

public class GOR1Predictor implements Predictor {
    private TrainedModel trainedModel;
    private int[][][] trainedMatrix;
    boolean predictWithProbs;

    public GOR1Predictor(TrainedModel trainedModel, boolean predictWithProbs) {
        this.trainedModel = trainedModel;
        this.trainedMatrix = trainedModel.getGor1ModelMatrix();
        this.predictWithProbs = predictWithProbs;
    }

    @Override
    public void predict(PredictedProteinRecord seqRecord) {
        String sequence = seqRecord.getSequence();
        int halfWindow = trainedModel.getHalfWindow();
        StringBuilder predictedSS = new StringBuilder();
        double[] scorePerState;
        double[][] stateProbabilities = null;

        if (sequence.length() < trainedModel.getWindowSize()) {
            predictedSS.append("-".repeat(sequence.length()));
        } else {
            predictedSS.append("-".repeat(halfWindow));
            stateProbabilities = new double[sequence.length() - 2 * halfWindow][];
        }

        for (int centralAASeqIdx = halfWindow; centralAASeqIdx < sequence.length() - halfWindow; centralAASeqIdx++) {
            if (AminoAcid.getIndex(sequence.charAt(centralAASeqIdx)) == -1) {
                predictedSS.append("C");
                double[] tempInsert = new double[trainedModel.getNumStates()];
                tempInsert[SecStructure.fromChar('C').ordinal()] = 1;
                stateProbabilities[centralAASeqIdx - halfWindow] = tempInsert;
                continue;
            }

            scorePerState = calculateWindowScores(sequence, centralAASeqIdx, halfWindow);
            double[] normalizedScores = softmax(scorePerState);
            stateProbabilities[centralAASeqIdx - halfWindow] = normalizedScores;

            int maxIndex = maxValueIndex(scorePerState);
            predictedSS.append(SecStructure.values()[maxIndex].toChar());
        }
        if (sequence.length() >= trainedModel.getWindowSize()) {
            predictedSS.append("-".repeat(halfWindow));
        }
        seqRecord.setSekStruc(predictedSS.toString());
        seqRecord.buildConfidences(stateProbabilities, halfWindow);
    }

    public double[] calculateWindowScores(String sequence, int centralAASeqIdx, int halfWindow) {
        double windowSumPerState;
        double[] scorePerState = new double[trainedModel.getNumStates()];

        for (int stateIdx = 0; stateIdx < trainedModel.getNumStates(); stateIdx++) {
            windowSumPerState = 0;

            double f_S = trainedModel.getStateCountGOR1()[stateIdx];
            double f_NotS = trainedModel.calculateStateCountSumGOR1() - f_S;

            for (int k = -halfWindow; k <= halfWindow; k++) {
                int currAAIdx = AminoAcid.getIndex(sequence.charAt(centralAASeqIdx + k));
                if (currAAIdx == -1) {
                    continue;
                }
                int currAAWindowIdx = halfWindow + k;

                double f_S_a = trainedMatrix[stateIdx][currAAIdx][currAAWindowIdx];
                double f_NotS_a = 0;

                for (int notStateIdx : notStateIndexes(stateIdx)) {
                    f_NotS_a += trainedMatrix[notStateIdx][currAAIdx][currAAWindowIdx];
                }

                double deltaInf = Math.log(f_S_a / f_NotS_a) + Math.log(f_NotS / f_S);
                windowSumPerState += deltaInf;
            }
            if (predictWithProbs) {
                windowSumPerState = sigmoid(windowSumPerState, stateIdx);
            }
            scorePerState[stateIdx] = windowSumPerState;
        }
        return scorePerState;
    }

    public double sigmoid(double deltaInf, int stateIdx) {
        double P_S = trainedModel.getStateProbabilityGOR1(stateIdx);
        double zaehler = Math.exp(deltaInf - Math.log((1 - P_S) / P_S));
        return zaehler / (zaehler + 1);
    }
}


