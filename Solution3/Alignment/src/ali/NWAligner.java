package ali;

import java.util.ArrayList;
import java.util.List;

public class NWAligner {
    private SubstitutionMatrix subsMatrix;
    private double gapPenalty;

    public NWAligner(SubstitutionMatrix subsMatrix, double gapPenalty) {
        this.subsMatrix = subsMatrix;
        this.gapPenalty = gapPenalty;
    }

    public double alignRecursive(String seq1, String seq2) {
        return recursive(seq1, seq2, seq1.length(), seq2.length());
    }

    private double recursive(String seq1, String seq2, int len1, int len2) {
        if (len1 == 0) {
            return len2 * gapPenalty;
        }
        if (len2 == 0) {
            return len1 * gapPenalty;
        }
        double score = subsMatrix.getSubScore(seq1.charAt(len1 - 1), seq2.charAt(len2 - 1));
        double match = recursive(seq1, seq2, len1 - 1, len2 - 1) + score;
        double gap1 = recursive(seq1, seq2, len1 - 1, len2) + gapPenalty;
        double gap2 = recursive(seq1, seq2, len1, len2 - 1) + gapPenalty;
        return Math.max(match, Math.max(gap1, gap2));
    }

    private double[][] fillMatrix(String seq1, String seq2, AlignmentMode mode) {
        int len1 = seq1.length();
        int len2 = seq2.length();
        double[][] matrix = new double[len1 + 1][len2 + 1];

        //Initialisieren für global für local und freeshift reichen nullen in der matrix
        if (mode == AlignmentMode.GLOBAL) {
            for (int i = 1; i <= len1; i++) {
                matrix[i][0] = i * gapPenalty;
            }
            for (int i = 1; i <= len2; i++) {
                matrix[0][i] = i * gapPenalty;
            }
        }
        //global und freeshift befüllen
        for (int i = 1; i <= len1; i++) {
            for (int j = 1; j <= len2; j++) {
                double diagonal = matrix[i - 1][j - 1] + subsMatrix.getSubScore(seq1.charAt(i - 1), seq2.charAt(j - 1));
                double top = matrix[i - 1][j] + gapPenalty;
                double left = matrix[i][j - 1] + gapPenalty;
                matrix[i][j] = Math.max(diagonal, Math.max(top, left));

                //für local
                if (mode == AlignmentMode.LOCAL) {
                    matrix[i][j] = Math.max(matrix[i][j], 0);
                }
            }
        }
        return matrix;
    }

    private String[] backtrack(double[][] matrix, String seq1, String seq2, AlignmentMode mode, List<int[]> path) {
        StringBuilder alignedSeq1 = new StringBuilder();
        StringBuilder alignedSeq2 = new StringBuilder();
        int[] pos = {seq1.length(), seq2.length()};
        switch (mode) {
            case GLOBAL:
                path.add(new int[]{pos[0], pos[1]});
                while (pos[0] > 0 || pos[1] > 0) {
                    oneStepBacktrack(matrix, alignedSeq1, alignedSeq2, seq1, seq2, pos);
                    path.add(new int[]{pos[0], pos[1]});
                }
                break;
            case LOCAL:
                pos = findMaxPos(matrix, seq1.length(), seq2.length(), mode);
                int[] localMax = {pos[0], pos[1]};
                for (int x = seq1.length(); x > localMax[0]; x--) {
                    alignedSeq1.append(seq1.charAt(x - 1));
                    alignedSeq2.append("-");
                }
                for (int x = seq2.length(); x > localMax[1]; x--) {
                    alignedSeq2.append(seq2.charAt(x - 1));
                    alignedSeq1.append("-");
                }
                path.add(new int[]{pos[0], pos[1]});
                while (!equalsWithTolerance(matrix[pos[0]][pos[1]], 0)) {
                    oneStepBacktrack(matrix, alignedSeq1, alignedSeq2, seq1, seq2, pos);
                    path.add(new int[]{pos[0], pos[1]});
                }
                for (int x = pos[0]; x > 0; x--) {
                    alignedSeq1.append(seq1.charAt(x - 1));
                    alignedSeq2.append("-");
                }
                for (int x = pos[1]; x > 0; x--) {
                    alignedSeq2.append(seq2.charAt(x - 1));
                    alignedSeq1.append("-");
                }
                break;
            case FREESHIFT:
                pos = findMaxPos(matrix, seq1.length(), seq2.length(), mode);
                int[] fsMax = {pos[0], pos[1]};
                for (int x = seq1.length(); x > fsMax[0]; x--) {
                    alignedSeq1.append(seq1.charAt(x - 1));
                    alignedSeq2.append("-");
                }
                for (int x = seq2.length(); x > fsMax[1]; x--) {
                    alignedSeq2.append(seq2.charAt(x - 1));
                    alignedSeq1.append("-");
                }
                path.add(new int[]{pos[0], pos[1]});
                while (pos[0] > 0 && pos[1] > 0) {
                    oneStepBacktrack(matrix, alignedSeq1, alignedSeq2, seq1, seq2, pos);
                    path.add(new int[]{pos[0], pos[1]});
                }
                while (pos[0] > 0) {
                    alignedSeq1.append(seq1.charAt(pos[0] - 1));
                    alignedSeq2.append("-");
                    pos[0]--;
                }
                while (pos[1] > 0) {
                    alignedSeq2.append(seq2.charAt(pos[1] - 1));
                    alignedSeq1.append("-");
                    pos[1]--;
                }
                break;
        }
        return new String[]{alignedSeq1.reverse().toString(), alignedSeq2.reverse().toString()};
    }

    private boolean equalsWithTolerance(double x, double y) {
        return Math.abs(x - y) <= 1e-9;
    }

    private int[] findMaxPos(double[][] matrix, int n, int m, AlignmentMode mode) {
        int[] pos = {n, m};
        if (mode == AlignmentMode.LOCAL) {
            pos[0] = 0;
            pos[1] = 0;
            for (int x = 0; x <= n; x++)
                for (int y = 0; y <= m; y++)
                    if (matrix[x][y] > matrix[pos[0]][pos[1]]) {
                        pos[0] = x;
                        pos[1] = y;
                    }
        } else if (mode == AlignmentMode.FREESHIFT) {
            pos[0] = 0;
            pos[1] = 0;
            for (int x = 0; x <= n; x++)
                if (matrix[x][m] > matrix[pos[0]][pos[1]]) {
                    pos[0] = x;
                    pos[1] = m;
                }
            for (int y = 0; y <= m; y++)
                if (matrix[n][y] > matrix[pos[0]][pos[1]]) {
                    pos[0] = n;
                    pos[1] = y;
                }
        }
        return pos;
    }

    private void oneStepBacktrack(double[][] matrix, StringBuilder alignedSeq1, StringBuilder alignedSeq2, String seq1, String seq2, int[] pos) {
        int i = pos[0];
        int j = pos[1];
        if (i > 0 && j > 0 && equalsWithTolerance(matrix[i][j], matrix[i - 1][j - 1] + subsMatrix.getSubScore(seq1.charAt(i - 1), seq2.charAt(j - 1)))) {
            alignedSeq1.append(seq1.charAt(i - 1));
            alignedSeq2.append(seq2.charAt(j - 1));
            pos[0] = i - 1;
            pos[1] = j - 1;
        } else if (i > 0 && equalsWithTolerance(matrix[i][j], matrix[i - 1][j] + gapPenalty)) {
            alignedSeq1.append(seq1.charAt(i - 1));
            alignedSeq2.append("-");
            pos[0] = i - 1;
        } else if (j > 0 && equalsWithTolerance(matrix[i][j], matrix[i][j - 1] + gapPenalty)) {
            alignedSeq1.append("-");
            alignedSeq2.append(seq2.charAt(j - 1));
            pos[1] = j - 1;
        }
    }

    public AlignmentResult align(String id1, String seq1, String id2, String seq2, AlignmentMode mode, boolean wantMatrix) {
        double[][] matrix = fillMatrix(seq1, seq2, mode);
        List<int[]> path = new ArrayList<>();
        String[] aligned = backtrack(matrix, seq1, seq2, mode, path);

        int[] pos = new int[2];
        double score = 0;
        switch (mode) {
            case GLOBAL:
                score = matrix[seq1.length()][seq2.length()];
                break;
            case LOCAL, FREESHIFT:
                pos = findMaxPos(matrix, seq1.length(), seq2.length(), mode);
                score = matrix[pos[0]][pos[1]];
                break;
        }
        if (wantMatrix) {
            return new AlignmentResult(id1, id2, aligned[0], aligned[1], score, matrix, path);
        }
        return new AlignmentResult(id1, id2, aligned[0], aligned[1], score);
    }

    public double[][] computeFixedPointScores(String seq1, String seq2) {
        int m = seq1.length();
        int n = seq2.length();

        double[][] forward = fillMatrix(seq1, seq2, AlignmentMode.GLOBAL);

        String rev1 = new StringBuilder(seq1).reverse().toString();
        String rev2 = new StringBuilder(seq2).reverse().toString();
        double[][] backward = fillMatrix(rev1, rev2, AlignmentMode.GLOBAL);

        double[][] fixedPoint = new double[m+1][n+1];


        for (int i = 0; i <= m ; i++) {
            for (int j = 0; j <= n; j++) {
                double subst = 0;
                if (i!=0 && j!=0) {
                     subst = subsMatrix.getSubScore(seq1.charAt(i - 1), seq2.charAt(j - 1));
                }
                fixedPoint[i][j] = forward[i][j] + backward[m - i][n - j] - subst;
            }
        }
        return fixedPoint;
    }

    public AlignmentResult alignFixedPoint(String id1, String seq1, String id2, String seq2, AlignmentMode mode, List<int[]> fixedPoints) {
        fixedPoints.sort((a, b) -> a[0] - b[0]);

        for (int k = 1; k < fixedPoints.size(); k++) {
            if (fixedPoints.get(k)[1] <= fixedPoints.get(k - 1)[1]) {
                throw new IllegalArgumentException("Fixed Points sind nicht aufsteigend");
            }
        }

        StringBuilder aligned1 = new StringBuilder();
        StringBuilder aligned2 = new StringBuilder();
        double totalScore = 0;
        int prevI = 0;
        int prevJ = 0;

        for (int[] fp : fixedPoints) {
            int fpI = fp[0];
            int fpJ = fp[1];


            String seg1 = seq1.substring(prevI, fpI - 1);
            String seg2 = seq2.substring(prevJ, fpJ - 1);

            if (!seg1.isEmpty() || !seg2.isEmpty()) {
                AlignmentResult segResult = align("", seg1, "", seg2, mode, false);
                totalScore += segResult.getScore();
                aligned1.append(segResult.getAlignedSequence1());
                aligned2.append(segResult.getAlignedSequence2());
            }
            totalScore += subsMatrix.getSubScore(seq1.charAt(fpI - 1), seq2.charAt(fpJ - 1));
            aligned1.append(seq1.charAt(fpI - 1));
            aligned2.append(seq2.charAt(fpJ - 1));

            prevI = fpI;
            prevJ = fpJ;
        }
        String tail1 = seq1.substring(prevI);
        String tail2 = seq2.substring(prevJ);

        if (!tail1.isEmpty() || !tail2.isEmpty()) {
            AlignmentResult tailResult = align("", tail1, "", tail2, mode, false);
            totalScore += tailResult.getScore();
            aligned1.append(tailResult.getAlignedSequence1());
            aligned2.append(tailResult.getAlignedSequence2());
        }
        return new AlignmentResult(id1, id2, aligned1.toString(), aligned2.toString(), totalScore);
    }
}
