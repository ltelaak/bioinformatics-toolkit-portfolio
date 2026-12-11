package vali;

import java.util.*;

public class AlignmentValidator {
    public AlignmentValidator() {
    }

    private Map<Integer, Integer> getResiduePairs(String seq1, String seq2) {
        Map<Integer, Integer> residuePairs = new HashMap<>();
        int pos1 = 0;
        int pos2 = 0;
        for (int i = 0; i < seq1.length(); i++) {
            char c1 = seq1.charAt(i);
            char c2 = seq2.charAt(i);
            if (c1 != '-' && c2 != '-') {
                residuePairs.put(pos2, pos1);
            }

            if (c1 != '-') {
                pos1++;
            }
            if (c2 != '-') {
                pos2++;
            }
        }
        return residuePairs;
    }
    private Set<List<Integer>> mapToSet(Map<Integer, Integer> map) {
        Set<List<Integer>> set = new HashSet<>();
        for (Map.Entry<Integer, Integer> entry : map.entrySet()) {
            set.add(List.of(entry.getKey(), entry.getValue()));
        }
        return set;
    }

    private double computeMSE(Map<Integer, Integer> predMap, Map<Integer, Integer> refMap) {
        int n = 0;
        double shiftSum = 0;
        for (int pos2 : predMap.keySet()) {
            if (refMap.containsKey(pos2)) {
                int shift = predMap.get(pos2)-refMap.get(pos2);
                shiftSum += Math.abs(shift);
                n++;
            }
        }
        if (n == 0) {
            return 0;
        }
        return shiftSum/n;
    }

    public ValidationResult validate(String pred1, String pred2, String ref1, String ref2) {
        Map<Integer, Integer> predMap = getResiduePairs(pred1, pred2);
        Map<Integer, Integer> refMap = getResiduePairs(ref1, ref2);

        Set<List<Integer>> predSet = mapToSet(predMap);
        Set<List<Integer>> refSet = mapToSet(refMap);

        Set<List<Integer>> correctPairs = new HashSet<>(predSet);
        correctPairs.retainAll(refSet);

        double sensitivity = (double) correctPairs.size() / refSet.size();
        double specificity = (double) correctPairs.size() / predSet.size();

        int n = 0;
        for (int pos2 : predMap.keySet()){
            if (refMap.containsKey(pos2)) {
                n++;
            }
        }
        double coverage = (double) n / predSet.size();
        double mse = computeMSE(predMap, refMap);
        double inverseMSE = computeMSE(getResiduePairs(pred2, pred1), getResiduePairs(ref2, ref1));

        return new ValidationResult(sensitivity, specificity, coverage, mse, inverseMSE, pred1, pred2, ref1, ref2);
    }
}
