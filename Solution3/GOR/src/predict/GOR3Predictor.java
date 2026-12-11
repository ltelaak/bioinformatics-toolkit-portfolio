/*package predict;

import common.*;

import java.util.ArrayList;

public class GOR3Predictor implements Predictor {
    private InformationModel iModel;
    private double[][][][] iMatrix;

    public GOR3Predictor(InformationModel iModel) {
        this.iModel = iModel;
        this.iMatrix = iModel.getGor3InfMatrix();
    }

    @Override
    public void predict(PredictedProteinRecord seqRecord) {
        String sequence = seqRecord.getSequence();
        int halfWindow = iModel.getHalfWindow();
        StringBuilder predictedSS = new StringBuilder();
        //Probabilities
        StringBuilder probH = new StringBuilder();
        StringBuilder probE = new StringBuilder();
        StringBuilder probC = new StringBuilder();
        double[] scorePerState;
        if (sequence.length() < iModel.getWindowSize()) {//wenn sequenz zu klein ist
            predictedSS.append("-".repeat(sequence.length()));
            probH.append("-".repeat(sequence.length()));
            probE.append("-".repeat(sequence.length()));
            probC.append("-".repeat(sequence.length()));
        } else {
            predictedSS.append("-".repeat(halfWindow));
            probH.append("-".repeat(halfWindow));
            probE.append("-".repeat(halfWindow));
            probC.append("-".repeat(halfWindow));
        }

        for (int i = halfWindow; i < sequence.length() - halfWindow; i++) {
            scorePerState = new double[iModel.getNumStates()];
            AminoAcid centralAA = AminoAcid.fromChar(sequence.charAt(i));
            if (centralAA == null) {
                predictedSS.append("C");
                continue;
            }
            int centralAAIdx = centralAA.ordinal();
            // Iterate over Window
            for (int j = i - halfWindow; j < i + halfWindow + 1; j++) {
                AminoAcid currAA = AminoAcid.fromChar(sequence.charAt(j));
                if (currAA == null) {
                    continue;
                }
                int currAAIdx = currAA.ordinal();
                int idxInWindow = halfWindow - (i - j);
                for (int stateIdx = 0; stateIdx < iModel.getNumStates(); stateIdx++) {
                    scorePerState[stateIdx] += iMatrix[stateIdx][centralAAIdx][currAAIdx][idxInWindow];
                }
            }
            double []scores = softmax(scorePerState);
            probH.append((int)Math.round(scores[0]*10));
            probE.append((int)Math.round(scores[1]*10));
            probC.append((int)Math.round(scores[2]*10));

            int maxIndex = maxValueIndex(scorePerState);
            predictedSS.append(SecStructure.values()[maxIndex].toChar());
        }
        if (sequence.length() >= iModel.getWindowSize()) {
            predictedSS.append("-".repeat(halfWindow));
            probH.append("-".repeat(halfWindow));
            probE.append("-".repeat(halfWindow));
            probC.append("-".repeat(halfWindow));
        }
        seqRecord.setSekStruc(predictedSS.toString());
        seqRecord.setProbsHelix(probH.toString());
        seqRecord.setProbsSheet(probE.toString());
        seqRecord.setProbsCoil(probC.toString());
    }
}*/

package predict;

import common.*;
import common.Enums.AminoAcid;
import common.Enums.SecStructure;
import common.SequenceData.PredictedProteinRecord;

public class GOR3Predictor implements Predictor {
    private TrainedModel trainedModel;
    private int[][][][] trainedMatrix;
    private boolean predictWithProbs;

    public GOR3Predictor(TrainedModel trainedModel, boolean predictWithProbs) {
        this.trainedModel = trainedModel;
        this.trainedMatrix = trainedModel.getGor3ModelMatrix();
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
        double windowSumPerState;
        for (int stateIdx = 0; stateIdx < trainedModel.getNumStates(); stateIdx++) {
            windowSumPerState = 0;
            // Iterate over Window
            for (int k = -halfWindow; k <= halfWindow; k++) {
                int currAAIdx = AminoAcid.getIndex(sequence.charAt(centralAASeqIdx + k));
                if (currAAIdx == -1) {
                    continue;
                }
                int currAAWindowIdx = halfWindow + k;
                double f_S_aj_ajk = trainedMatrix[stateIdx][centralAAIdx][currAAIdx][currAAWindowIdx];
                double f_NotS_aj_ajk = 0;
                double f_S_aj = trainedModel.getStateCountGOR3()[stateIdx][centralAAIdx];
                double f_NotS_aj = trainedModel.calculateStateCountSumGOR3(centralAAIdx) - f_S_aj;
                for (int notStateIdx : notStateIndexes(stateIdx)) {
                    f_NotS_aj_ajk += trainedMatrix[notStateIdx][centralAAIdx][currAAIdx][currAAWindowIdx];
                }
                double left = Math.log(f_S_aj_ajk / f_NotS_aj_ajk);
                double right = Math.log(f_NotS_aj / f_S_aj);
                double deltaInf = left + right;

                windowSumPerState += deltaInf;
            }
            if (predictWithProbs) {
                windowSumPerState = sigmoid(windowSumPerState, stateIdx, centralAAIdx);
            }
            scorePerState[stateIdx] = windowSumPerState;
        }
        return scorePerState;
    }

    public double sigmoid(double deltaInf, int stateIdx, int centralAAIdx) {
        double P_S = trainedModel.getStateProbabilityGOR3(stateIdx, centralAAIdx);
        double zaehler = Math.exp(deltaInf - Math.log((1 - P_S) / P_S));
        return zaehler / (zaehler + 1);
    }
}