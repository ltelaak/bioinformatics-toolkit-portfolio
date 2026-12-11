package common.SequenceData;

public class ProteinRecord {//kein enum, da viele verschiedene werte(für uns 513)
    private final String id;
    private final String sequence;
    private String sekStruc;

    public ProteinRecord(String id, String sequence, String secStruc) {
        this.id = id;
        this.sequence = sequence;
        if (sequence.length() != secStruc.length()) {
            throw new IllegalArgumentException("Sequenz matched nicht zur struktur");
        }
        this.sekStruc = secStruc;
    }

    public ProteinRecord(String id, String sequence) {
        this.id = id;
        this.sequence = sequence;
        this.sekStruc = "";
    }

    public String getSekStructure() {
        return sekStruc;
    }

    public String getId() {
        return id;
    }

    public String getSequence() {
        return sequence;
    }

    public void setSekStruc(String sekStruc) {
        this.sekStruc = sekStruc;
    }
}
