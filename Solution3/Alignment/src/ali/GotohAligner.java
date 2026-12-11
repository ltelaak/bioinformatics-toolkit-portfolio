package ali;

import java.util.ArrayList;
import java.util.List;

public class GotohAligner {

    private SubstitutionMatrix matrix;
    private int gapOpen;
    private int gapExtend;
    private List<int[]> tracebackPath = new ArrayList<int[]>();

    private int NEG = Integer.MIN_VALUE / 4;

    String alignedA = "";
    String alignedB = "";

    public GotohAligner(SubstitutionMatrix matrix, int gapOpen, int gapExtend) {
        if (matrix == null) {
            throw new IllegalArgumentException("matrix musst not be null");
        }
        this.matrix = matrix;
        this.gapOpen = gapOpen;
        this.gapExtend = gapExtend;
    }

    public AlignmentResult fixedPointAlign(String idA, String seqA, String idB, String seqB, List<int[]> fixedPoints, AlignmentMode mode) {
        //sortiert fixpunkte aufsteigend nach erster Koordiante
        fixedPoints.sort((a, b) -> a[0] - b[0]);

        StringBuilder fullAliA = new StringBuilder();
        StringBuilder fullAliB = new StringBuilder();
        double totalScore = 0;

        int prevI = 0, prevJ = 0;

        for (int[] fp : fixedPoints) {
            int fpI = fp[0];
            int fpJ = fp[1];


            String subA = seqA.substring(prevI, fpI);
            String subB = seqB.substring(prevJ, fpJ);

            AlignmentResult sub = gotohAlign(idA, subA, idB, subB, mode);
            fullAliA.append(sub.getAlignedSequence1());
            fullAliB.append(sub.getAlignedSequence2());
            totalScore += sub.getScore();

            prevI = fpI;
            prevJ = fpJ;
        }

        // alignen des rests bis zum Ende der Sequenz
        String subA = seqA.substring(prevI);
        String subB = seqB.substring(prevJ);
        AlignmentResult sub = gotohAlign(idA, subA, idB, subB, mode);
        fullAliA.append(sub.getAlignedSequence1());
        fullAliB.append(sub.getAlignedSequence2());
        totalScore += sub.getScore();

        return new AlignmentResult(idA, idB, fullAliA.toString(), fullAliB.toString(), totalScore, null, null, null, tracebackPath);

    }

    /*public double[][] computeFixedPointScores(String seqA, String seqB) {
        int n = seqA.length();
        int m = seqB.length();
        double[][] fpScores = new double[n + 1][m + 1];

        double[][] forward = new double[n + 1][m + 1];
        for (int i = 0; i <= n; i++) {
            for (int j = 0; j <= m; j++) {
                String subA = seqA.substring(0, i);
                String subB = seqB.substring(0, j);
                AlignmentResult r = gotohAlign("a", subA, "b", subB, AlignmentMode.GLOBAL);

                forward[i][j] = r.getScore();
            }
        }
        for (int i = 0; i <= n; i++) {
            for (int j = 0; j <= m; j++) {
                String subA = seqA.substring(i);
                String subB = seqB.substring(j);
                AlignmentResult r = gotohAlign("a", subA, "b", subB, AlignmentMode.GLOBAL);

                fpScores[i][j] = forward[i][j] + r.getScore();
            }
        }
        return fpScores;
    }*/

    public double[][] computeFixedPointScores(String seqA, String seqB) {
        int n = seqA.length();
        int m = seqB.length();

        double[][] forward = gotohForwardMatrix(seqA, seqB);

        String revA = new StringBuilder(seqA).reverse().toString();
        String revB = new StringBuilder(seqB).reverse().toString();
        double[][] revMatrix = gotohForwardMatrix(revA, revB);

        double[][] fpScores = new double[n + 1][m + 1];
        for (int i = 0; i <= n; i++) {
            for (int j = 0; j <= m; j++) {
                fpScores[i][j] = forward[i][j] + revMatrix[n - i][m - j];
            }
        }
        return fpScores;
    }


    private double[][] gotohForwardMatrix(String seqA, String seqB) {
        int n = seqA.length();
        int m = seqB.length();

        double[][] A = new double[n + 1][m + 1];
        double[][] I = new double[n + 1][m + 1];
        double[][] D = new double[n + 1][m + 1];

        // identisch zu initGlobal
        A[0][0] = 0;
        I[0][0] = NEG;
        D[0][0] = NEG;

        for (int i = 1; i <= n; i++) {
            A[i][0] = gapOpen + i * gapExtend;
            I[i][0] = NEG;
            D[i][0] = NEG;
        }
        for (int j = 1; j <= m; j++) {
            A[0][j] = gapOpen + j * gapExtend;
            I[0][j] = NEG;
            D[0][j] = NEG;
        }

        // identisch zu fillAffine (GLOBAL)
        for (int i = 1; i <= n; i++) {
            char ai = seqA.charAt(i - 1);
            for (int j = 1; j <= m; j++) {
                char bj = seqB.charAt(j - 1);

                I[i][j] = Math.max(A[i - 1][j] + gapOpen + gapExtend,
                        I[i - 1][j] + gapExtend);

                D[i][j] = Math.max(A[i][j - 1] + gapOpen + gapExtend,
                        D[i][j - 1] + gapExtend);

                double sub = matrix.getSubScore(ai, bj);
                A[i][j] = Math.max(A[i - 1][j - 1] + sub,
                        Math.max(I[i][j], D[i][j]));
            }
        }
        return A;
    }


    public AlignmentResult gotohAlign(String idA, String seqA, String idB, String seqB, AlignmentMode mode) {
        if (seqA == null || seqB == null) {
            throw new IllegalArgumentException("seqA and seqB must not be null");
        }
        double score = Double.NEGATIVE_INFINITY;
        int n = seqA.length();
        int m = seqB.length();
        int i = 0;
        int j = 0;

        double[][] A = new double[n + 1][m + 1];
        double[][] I = new double[n + 1][m + 1];
        double[][] D = new double[n + 1][m + 1];

        if (mode == AlignmentMode.GLOBAL) {
            initGlobal(A, I, D, n, m);
            fillAffine(A, I, D, seqA, seqB, AlignmentMode.GLOBAL);
            score = A[n][m];
            traceback(A, I, D, seqA, seqB, AlignmentMode.GLOBAL, n, m);

        } else if (mode == AlignmentMode.LOCAL) {
            initLocal(A, I, D, n, m);
            fillAffine(A, I, D, seqA, seqB, AlignmentMode.LOCAL);
            for (int x = 0; x <= n; x++) {
                for (int y = 0; y <= m; y++) {
                    if (A[x][y] > score) {
                        score = A[x][y];
                        i = x;
                        j = y;
                    }
                }
            }
            traceback(A, I, D, seqA, seqB, AlignmentMode.LOCAL, i, j);
        }

        else if (mode == AlignmentMode.FREESHIFT) {
            initFreeShift(A, I, D, n, m);
            fillAffine(A, I, D, seqA, seqB, AlignmentMode.GLOBAL);
            for (int x = 0; x <= n; x++)
                if (A[x][m] > score) {
                    score = A[x][m];
                    i = x;
                    j = m;
                }
            for (int y = 0; y <= m; y++)
                if (A[n][y] > score) {
                    score = A[n][y];
                    i = n;
                    j = y;
                }
            traceback(A, I, D, seqA, seqB, AlignmentMode.FREESHIFT, i, j);
        }

        AlignmentResult result = new AlignmentResult(idA, idB, alignedA, alignedB, score, A, I, D, tracebackPath);
        return result;
    }


    public void initGlobal(double[][] A, double[][] I, double[][] D, int n, int m) {

        A[0][0] = 0;
        I[0][0] = D[0][0] = NEG;

        for (int i = 1; i <= n; i++) {
            A[i][0] = gapOpen + i * gapExtend;
            I[i][0] = NEG;
            D[i][0] = NEG;
        }

        for (int j = 1; j <= m; j++) {
            A[0][j] = gapOpen + j * gapExtend;
            I[0][j] = NEG;
            D[0][j] = NEG;

        }
    }

    // initialisierung mit nullen anstatt mit strafen weil gaps am anfang und am ende kostenlos
    public void initFreeShift(double[][] A, double[][] I, double[][] D, int n, int m) {

        A[0][0] = 0;
        I[0][0] = NEG;
        D[0][0] = NEG;

        for (int i = 0; i <= n; i++) {
            A[i][0] = 0;
            D[i][0] = NEG;// wir wollen kein Gap aus dem nichts starten lassen
            I[i][0] = 0;
        }

        for (int j = 0; j <= m; j++) {
            A[0][j] = 0;
            I[0][j] = NEG;
            D[0][j] = 0;
        }

    }

    // Ein Lokales ALignment soll überall sinnvoll also nur in a starten dürfen
    public void initLocal(double[][] A, double[][] I, double[][] D, int n, int m) {

        A[0][0] = 0;
        I[0][0] = 0;
        D[0][0] = 0;

        for (int i = 0; i <= n; i++) {
            A[i][0] = 0; // null weil Alignment überall starten kann
            D[i][0] = NEG;  // I/B NEG damit kein Gap aus dem nichts startet
            I[i][0] = NEG;
        }

        for (int j = 0; j <= m; j++) {
            A[0][j] = 0;
            I[0][j] = NEG;
            D[0][j] = NEG;
        }

    }


    public void fillAffine(double[][] A, double[][] I, double[][] D, String a, String b, AlignmentMode mode) {
        int n = a.length();
        int m = b.length();

        for (int i = 1; i <= n; i++) {
            char ai = a.charAt(i - 1);

            for (int j = 1; j <= m; j++) {
                char bj = b.charAt(j - 1);

                // berechnen der DP werte für I
                double openI = A[i - 1][j] + gapOpen + gapExtend;
                double extendI = I[i - 1][j] + gapExtend;
                I[i][j] = Math.max(openI, extendI);

                // berechnen der DP werte für D
                double openD = A[i][j - 1] + gapOpen + gapExtend;
                double extendD = D[i][j - 1] + gapExtend;
                D[i][j] = Math.max(openD, extendD);

                //berechnen der DP werte für A
                double sub = matrix.getSubScore(ai, bj);
                double diag = A[i - 1][j - 1] + sub;
                A[i][j] = Math.max(diag, Math.max(I[i][j], D[i][j]));

                if (mode == AlignmentMode.LOCAL) {
                    A[i][j] = Math.max(0, A[i][j]);
                }

            }
        }

    }


    private boolean eq(double x, double y) {
        return Math.abs(x - y) <= 1e-9;
    }

    public void traceback(double[][] A, double[][] I, double[][] D, String a, String b, AlignmentMode mode, int i, int j) {

        tracebackPath.clear();

        StringBuilder aliA = new StringBuilder();
        StringBuilder aliB = new StringBuilder();

        if (mode == AlignmentMode.GLOBAL) {
            i = a.length();
            j = b.length();
        }

        if (mode != AlignmentMode.GLOBAL) {
            for (int x = a.length(); x > i; x--) {
                aliA.append(a.charAt(x - 1));
                aliB.append('-');
            }
            for (int x = b.length(); x > j; x--) {
                aliA.append('-');
                aliB.append(b.charAt(x - 1));
            }
        }

        //startposition
        tracebackPath.add(new int[]{i, j});


        while (i > 0 || j > 0) {
            // Zelle mit score <= 0 ist Start des optimalen lokalen Alignments
            if (mode == AlignmentMode.LOCAL && A[i][j] <= 0) {
                while (j > 0) {
                    aliA.append('-');
                    aliB.append(b.charAt(j - 1));
                    j--;
                }
                while (i > 0) {
                    aliA.append(a.charAt(i - 1));
                    aliB.append('-');
                    i--;
                }
                break;
            }
            // stoppt sobald der Rand erreicht wird
            if (mode == AlignmentMode.FREESHIFT && (i == 0 || j == 0)) {
                while (j > 0) {
                    aliA.append('-');
                    aliB.append(b.charAt(j - 1));
                    j--;
                }
                while (i > 0) {
                    aliA.append(a.charAt(i - 1));
                    aliB.append('-');
                    i--;
                }
                break;
            }
            //case: diagonal
            if (i > 0 && j > 0 && eq(A[i][j], (A[i - 1][j - 1] + matrix.getSubScore(a.charAt(i - 1), b.charAt(j - 1))))) {
                i--;
                j--;
                aliA.append(a.charAt(i));
                aliB.append(b.charAt(j));
                tracebackPath.add(new int[]{i, j});
            }
            //case: wir kommen von oben
            else if (i > 0 && eq(A[i][j], I[i][j])) {

                int k = 0;
                while (!eq(A[i][j], (A[i - k][j] + k * gapExtend + gapOpen))) {
                    aliB.append('-');
                    aliA.append(a.charAt(i - k - 1));
                    k++;
                    tracebackPath.add(new int[]{i - k, j});
                }
                i = i - k;

            }
            //case: wir kommen von links
            else if (j > 0 && eq(A[i][j], D[i][j])) {

                int k = 0;
                while (!eq(A[i][j], (A[i][j - k] + k * gapExtend + gapOpen))) {
                    aliA.append('-');
                    aliB.append(b.charAt(j - k - 1));
                    k++;
                    tracebackPath.add(new int[]{i, j - k});
                }
                j = j - k;


            } else {
                //adden der letzten sequenzen
                if (i == 0) {
                    while (j > 0) {
                        aliA.append('-');
                        aliB.append(b.charAt(j - 1));
                        j--;
                    }
                    break;
                }
                if (j == 0) {
                    while (i > 0) {
                        aliB.append('-');
                        aliA.append(a.charAt(i - 1));
                        i--;
                    }
                    break;
                }

                throw new IllegalStateException("Traceback stuck at(" + i + "," + j + ")");
            }
        }

        alignedA = aliA.reverse().toString();
        alignedB = aliB.reverse().toString();
    }
}
