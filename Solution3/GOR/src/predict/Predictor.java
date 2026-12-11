package predict;

import common.SequenceData.PredictedProteinRecord;
import common.PredictionResult;
import common.Enums.SecStructure;

import java.util.ArrayList;

public interface Predictor {
    default PredictionResult predictAll(ArrayList<PredictedProteinRecord> seqRecords) {
        PredictionResult predictions = new PredictionResult();
        for (PredictedProteinRecord seqRecord : seqRecords) {
            predict(seqRecord);
            predictions.addPrediction(seqRecord);
        }
        return predictions;
    }

    void predict(PredictedProteinRecord seqRecord);

    default int maxValueIndex(double[] arr) {
        int maxIndex = 0;
        for (int i = 1; i < arr.length; i++) {
            if (arr[i] > arr[maxIndex]) {
                maxIndex = i;
            }
        }
        return maxIndex;
    }

    default double[] softmax(double[] scores) {
        double sum = 0;
        double[] probs = new double[scores.length];
        for (int i = 0; i < scores.length; i++) {
            probs[i] = Math.exp(scores[i]);
            sum += probs[i];
        }
        for (int i = 0; i < probs.length; i++) {
            probs[i] /= sum;
        }
        return probs;
    }

    default ArrayList<Integer> notStateIndexes(int stateIdx) {
        ArrayList<Integer> indexes = new ArrayList<>();
        for (int notStateIdx = 0; notStateIdx < SecStructure.values().length; notStateIdx++) {
            if (notStateIdx != stateIdx) {
                indexes.add(notStateIdx);
            }
        }
        return indexes;
    }
}
