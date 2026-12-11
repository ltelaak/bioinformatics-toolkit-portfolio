package predict;

import common.Enums.AminoAcid;
import common.SequenceData.PredictedProteinRecord;
import common.Enums.SecStructure;
import common.TrainedModel;

public class GOR4Predictor implements Predictor {
    TrainedModel trainedModel;
    int[][][][] matrixGOR3;
    int[][][][][][] matrixGOR4;

    public GOR4Predictor(TrainedModel trainedModel) {
        this.trainedModel = trainedModel;
        this.matrixGOR3 = trainedModel.getGor3ModelMatrix();
        this.matrixGOR4 = trainedModel.getGor4ModelMatrix();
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
            int centralAAIdx = AminoAcid.getIndex(sequence.charAt(centralAASeqIdx));
            if (centralAAIdx == -1) {
                predictedSS.append("C");
                double[] tempInsert = new double[trainedModel.getNumStates()];
                tempInsert[SecStructure.fromChar('C').ordinal()] = 1;
                stateProbabilities[centralAASeqIdx - halfWindow] = tempInsert;
                continue;
            }

            scorePerState = calculateWindowScores(sequence, centralAASeqIdx, halfWindow, centralAAIdx);
            double[] normalizedScores = softmax(scorePerState); //packt die 3 scores einer position in ein double [](softmax aus predictor interface)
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

    public double[] calculateWindowScores(String sequence, int centralAASeqIdx, int halfWindow, int centralAAIdx) {
        double[] scorePerState = new double[trainedModel.getNumStates()];

        for (int stateIdx = 0; stateIdx < trainedModel.getNumStates(); stateIdx++) {
            double leftSum = 0;
            for (int k = -halfWindow; k <= halfWindow; k++) {
                for (int l = k + 1; l <= halfWindow; l++) {
                    int leftAAWindowIdx = k + halfWindow;
                    int rightAAWindowIdx = l + halfWindow;
                    int leftAAIdx = AminoAcid.getIndex(sequence.charAt(centralAASeqIdx + k));
                    int rightAAIdx = AminoAcid.getIndex(sequence.charAt(centralAASeqIdx + l));
                    if (leftAAIdx == -1 || rightAAIdx == -1) {
                        continue;
                    }
                    double f_Sj_ajk_ajl = matrixGOR4[stateIdx][centralAAIdx][leftAAIdx][leftAAWindowIdx][rightAAIdx][rightAAWindowIdx];
                    double f_NotSj_ajk_ajl = 0;
                    for (int notStateIdx : notStateIndexes(stateIdx)) {
                        f_NotSj_ajk_ajl += matrixGOR4[notStateIdx][centralAAIdx][leftAAIdx][leftAAWindowIdx][rightAAIdx][rightAAWindowIdx];
                    }
                    leftSum += Math.log((f_Sj_ajk_ajl + 1.0) / (f_NotSj_ajk_ajl + 1.0));
                }
            }
            leftSum *= (2 / ((double) trainedModel.getWindowSize()));

            double rightSum = 0;
            for (int k = -halfWindow; k <= halfWindow; k++) {
                int otherAAWindowIdx = k + halfWindow;
                int otherAAIdx = AminoAcid.getIndex(sequence.charAt(centralAASeqIdx + k));
                if (otherAAIdx == -1) {
                    continue;
                }
                double f_Sj_ajk = matrixGOR3[stateIdx][centralAAIdx][otherAAIdx][otherAAWindowIdx];
                double f_NotSj_ajk = 0;
                for (int notStateIdx : notStateIndexes(stateIdx)) {
                    f_NotSj_ajk += matrixGOR3[notStateIdx][centralAAIdx][otherAAIdx][otherAAWindowIdx];
                }
                rightSum += Math.log((f_Sj_ajk + 1.0) / (f_NotSj_ajk + 1.0));
            }
            rightSum *= ((2 * halfWindow - 1) / ((double) trainedModel.getWindowSize()));

            scorePerState[stateIdx] = leftSum - rightSum;
        }
        return scorePerState;
    }
}
