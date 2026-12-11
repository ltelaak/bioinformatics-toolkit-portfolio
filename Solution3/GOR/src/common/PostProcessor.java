package common;

import common.Enums.SecStructure;
import common.SequenceData.PredictedProteinRecord;

import java.util.Arrays;
import java.util.Comparator;
import java.util.stream.IntStream;

public class PostProcessor {

    public static void postProcessAll(PredictionResult predictionResult, int halfWindow) {
        for (PredictedProteinRecord prediction : predictionResult.getPredictions()) {
            postProcess(prediction, halfWindow);
        }
    }

    public static void postProcess(PredictedProteinRecord seqRecord, int halfWindow) {
        String secStructure = seqRecord.getSekStructure();
        StringBuilder sb = new StringBuilder();

        for (int i = 0; i < secStructure.length(); i++) {
            char currStateChar = secStructure.charAt(i);
            if (currStateChar == '-') {
                sb.append('-');
                continue;
            }
            char charBefore = secStructure.charAt(i - 1);
            char charAfter = secStructure.charAt(i + 1);
            if (charAfter == '-' && charBefore == '-') {
                sb.append(currStateChar);
                continue;
            }
            if ((currStateChar == 'H' || currStateChar == 'E') && currStateChar != charAfter && currStateChar != charBefore) {
                if (charAfter == '-') {
                    sb.append(charBefore);
                    continue;
                } else if (charBefore == '-') {
                    sb.append(charAfter);
                    continue;
                }
                if (charBefore == charAfter) {
                    sb.append(charAfter);
                } else {
                    int secondHighestProbIdx = getSecondHighestProbIdx(seqRecord, i - halfWindow);
                    sb.append(SecStructure.values()[secondHighestProbIdx].toChar());
                }
                continue;
            }
            sb.append(currStateChar);
        }
        seqRecord.setSekStruc(sb.toString());
    }

    public static int getSecondHighestProbIdx(PredictedProteinRecord seqRecord, int atIdx) {
        int[] confidences = seqRecord.getStateConfidences()[atIdx];
        int maxIdx = 0;
        int secondMaxIdx = -1;
        for (int i = 1; i < confidences.length; i++) {
            if (confidences[i] > confidences[maxIdx]) {
                secondMaxIdx = maxIdx;
                maxIdx = i;
            } else if (secondMaxIdx == -1 || confidences[i] > confidences[secondMaxIdx]) {
                secondMaxIdx = i;
            }
        }
        return secondMaxIdx;
    }
}
