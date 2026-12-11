package vali;

public class ValidationResult {
    private double sensitivity;
    private double specificity;
    private double coverage;
    private double mse;
    private double inverseMSE;
    private double alignmentScore;
    private String id1;
    private String id2;
    private String predicted1;
    private String predicted2;
    private String reference1;
    private String reference2;
    private String header;

    public ValidationResult(double sensitivity, double specificity, double coverage, double mse, double inverseMSE, String predicted1, String predicted2, String reference1, String reference2) {
        this.sensitivity = sensitivity;
        this.specificity = specificity;
        this.coverage = coverage;
        this.mse = mse;
        this.inverseMSE = inverseMSE;
        this.alignmentScore = 0.0;
        this.id1 = null;
        this.id2 = null;
        this.predicted1 = predicted1;
        this.predicted2 = predicted2;
        this.reference1 = reference1;
        this.reference2 = reference2;
        this.header = null;
    }

    public double getSensitivity() {
        return sensitivity;
    }

    public double getSpecificity() {
        return specificity;
    }

    public double getCoverage() {
        return coverage;
    }

    public double getMse() {
        return mse;
    }

    public double getInverseMSE() {
        return inverseMSE;
    }

    public String getId1() {
        return id1;
    }

    public String getId2() {
        return id2;
    }

    public String getPredicted1() {
        return predicted1;
    }

    public String getPredicted2() {
        return predicted2;
    }

    public String getReference1() {
        return reference1;
    }

    public String getReference2() {
        return reference2;
    }

    public void setId2(String id2) {
        this.id2 = id2;
    }

    public void setId1(String id1) {
        this.id1 = id1;
    }

    public double getAlignmentScore() {
        return alignmentScore;
    }

    public String getHeader() {
        return header;
    }

    public void setHeader(String header) {
        this.header = header;
    }

    public void setAlignmentScore(double alignmentScore) {
        this.alignmentScore = alignmentScore;
    }
}
