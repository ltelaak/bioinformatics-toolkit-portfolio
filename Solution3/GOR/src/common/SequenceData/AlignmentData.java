package common.SequenceData;

import java.util.List;

public class AlignmentData {//alle daten die wir als den aln files brauchen
    public String id;
    public String Reeferenzseq;
    public List<String> homologSequences;

    public AlignmentData(String id, String Referenzseq, List<String> homologSequences) {
        this.id = id;
        this.Reeferenzseq = Referenzseq;
        this.homologSequences = homologSequences;
    }
}
