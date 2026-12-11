package ali;

import java.util.List;

public class AlignmentResult {
    private final String id1;
    private final String id2;
    private final String alignedSequence1;
    private final String alignedSequence2;
    private final double score;
    private final double[][] matrixA;
    private final double[][] matrixI;
    private final double[][] matrixD;
    private final List<int[]> tracebackPath;

    public AlignmentResult(String id1, String id2, double score) {
        this.id1 = id1;
        this.id2 = id2;
        this.alignedSequence1 = null;
        this.alignedSequence2 = null;
        this.score = score;
        this.matrixA = null;
        this.matrixI = null;
        this.matrixD = null;
        this.tracebackPath = null;
    }

    public AlignmentResult(String id1, String id2, String alignedSequence1, String alignedSequence2, double score) {
        this.id1 = id1;
        this.id2 = id2;
        this.alignedSequence1 = alignedSequence1;
        this.alignedSequence2 = alignedSequence2;
        this.score = score;
        this.matrixA = null;
        this.matrixI = null;
        this.matrixD = null;
        this.tracebackPath = null;
    }

    public AlignmentResult(String id1, String id2, String alignedSequence1, String alignedSequence2, double score, double[][] matrixA, List<int[]> tracebackPath) {
        this.id1 = id1;
        this.id2 = id2;
        this.alignedSequence1 = alignedSequence1;
        this.alignedSequence2 = alignedSequence2;
        this.score = score;
        this.matrixA = matrixA;
        this.matrixI = null;
        this.matrixD = null;
        this.tracebackPath = tracebackPath;
    }

    public AlignmentResult(String id1, String id2, double score, double[][] matrixA, List<int[]> tracebackPath) {
        this.id1 = id1;
        this.id2 = id2;
        this.alignedSequence1 = null;
        this.alignedSequence2 = null;
        this.score = score;
        this.matrixA = matrixA;
        this.matrixI = null;
        this.matrixD = null;
        this.tracebackPath = tracebackPath;
    }

    public AlignmentResult(String id1, String id2, double score, double[][] matrixA, double[][] matrixI, double[][] matrixD, List<int[]> tracebackPath) {
        this.id1 = id1;
        this.id2 = id2;
        this.alignedSequence1 = null;
        this.alignedSequence2 = null;
        this.score = score;
        this.matrixA = matrixA;
        this.matrixI = matrixI;
        this.matrixD = matrixD;
        this.tracebackPath = tracebackPath;
    }

    public AlignmentResult(String id1, String id2, String alignedSequence1, String alignedSequence2, double score, double[][] matrixA, double[][] matrixI, double[][] matrixD, List<int[]> tracebackPath) {
        this.id1 = id1;
        this.id2 = id2;
        this.alignedSequence1 = alignedSequence1;
        this.alignedSequence2 = alignedSequence2;
        this.score = score;
        this.matrixA = matrixA;
        this.matrixI = matrixI;
        this.matrixD = matrixD;
        this.tracebackPath = tracebackPath;
    }

    public String getId1() {
        return id1;
    }

    public String getId2() {
        return id2;
    }

    public String getAlignedSequence1() {
        return alignedSequence1;
    }

    public String getAlignedSequence2() {
        return alignedSequence2;
    }

    public double getScore() {
        return score;
    }

    public double[][] getMatrixA() {
        return matrixA;
    }

    public double[][] getMatrixI() {
        return matrixI;
    }

    public double[][] getMatrixD() {
        return matrixD;
    }

    public List<int[]> getTracebackPath() { return tracebackPath; }
}

