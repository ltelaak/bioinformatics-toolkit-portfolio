package validation;

import java.util.ArrayList;
import java.util.List;

import static java.lang.Math.max;
import static java.lang.Math.min;

public class SOVCalc {
    public static double[] computeSOV(String observed, String predicted) {
        double totalNumerator = 0;
        double totalN = 0;
        char[] states = {'H', 'E', 'C'};
        double[] stateNum = new double[3];
        double[] stateN = new double[3];

        //observed und predicted anpassen (ohne windowsize, da da keine prediction)
        int start = 0;
        int end = predicted.length()-1;
        while (start < predicted.length()&& predicted.charAt(start) == '-') {
            start++;
        }
        while (end>=0&&predicted.charAt(end) == '-') {
            end--;
        }
        if (start >= end) {//falls predicted komplett aus "-" besteht
            return new double[8];
        }
        observed=observed.substring(start,end+1);
        predicted=predicted.substring(start,end+1);

        for (int s = 0; s < 3; s++) {
            char state = states[s];
            List<int[]> seq1List = findSegments(observed, state);
            List<int[]> seq2List = findSegments(predicted, state);

            for (int[] s1 : seq1List) {
                List<int[]> overlapping = new ArrayList<>();
                for (int[] s2 : seq2List) {
                    if (findOverlap(s1, s2)) overlapping.add(s2);
                }
                if (overlapping.isEmpty()) {
                    stateN[s] += s1[1] - s1[0] + 1;
                } else {

                    for (int[] s2 : overlapping) {
                        int lenS1 = s1[1] - s1[0] + 1;
                        int lenS2 = s2[1] - s2[0] + 1;
                        
                        int minov = min(s1[1], s2[1]) - max(s1[0], s2[0]) + 1;
                        int maxov = max(s1[1], s2[1]) - min(s1[0], s2[0]) + 1;
                        int delta = min(min(maxov - minov, minov), min(lenS1 / 2, lenS2 / 2));
                        stateNum[s] += (double)(minov + delta) / maxov * lenS1;
                        stateN[s] += lenS1; // für jedes observed segment s1 wird stateN(s) wird um die länge des segments erhöht
                    }

                }
            }
        }
        totalNumerator = stateNum[0] + stateNum[1] + stateNum[2];
        totalN = stateN[0] + stateN[1] + stateN[2];
        return new double[]{totalNumerator, totalN, stateNum[0], stateN[0], stateNum[1], stateN[1], stateNum[2], stateN[2]};

    }

    public static List<int[]> findSegments(String ss, char state){//muss 2 mal aufgerufen werden(2 seq)
        List<int[]> list = new ArrayList<>();
        int i=0;
        while (i<ss.length()) {
            if (ss.charAt(i)==state) {
                int start = i;
                while (i<ss.length()&&ss.charAt(i)==state) {
                    i++;

                }
                list.add(new int[]{start,i-1});//0 basiert ( anfang,ende )
            }
            else i++;
        }
        return list;
    }


    public static boolean findOverlap(int[] segment1, int[] segment2){
        if (segment1[0]<=segment2[1] && segment2[0]<=segment1[1]) { //0==Anfang,1==Ende
            return true;
        }
        return false;

    }
}
