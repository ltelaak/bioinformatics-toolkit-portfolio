package ali;

public class Checkscore {


    public Checkscore() {}

    public double score(String a, String b, SubstitutionMatrix m, double gap, AlignmentMode mode){
        double score = 0.0;

        if(mode != AlignmentMode.GLOBAL) {
            String[] seqs = getNonPaddedAlignmenlts(a, b);
            a = seqs[0];
            b = seqs[1];
        }

        int n = a.length();
        if (n != b.length()){
            throw new IllegalArgumentException("Alignmentss must have same length");
        }

        for(int i = 0; i < n; i++){
            char c1 = a.charAt(i);
            char c2 = b.charAt(i);

            if(c1 != '-' && c2 != '-'){
                score += m.getSubScore(c1,c2);
            }
            else if(c1 == '-' && c2 != '-' ){
                score += gap;
            }
            else if(c1 != '-'&& c2 == '-' ){
                score += gap;
            }
            else{
                throw new IllegalArgumentException("Invalid column '--' at i: " + i);
            }
        }

        return score;
    }


    public double score(String a, String b, SubstitutionMatrix m, double gapOpen, double gapExtend, AlignmentMode mode ){
        double score = 0.0;
        boolean inGap1 = false;
        boolean inGap2 = false;

        if(mode != AlignmentMode.GLOBAL) {
            String[] seqs = getNonPaddedAlignmenlts(a, b);
            a = seqs[0];
            b = seqs[1];
        }
        int n = a.length();
        if (n != b.length()){
            throw new IllegalArgumentException("Alignmentss must have same length");
        }

        for(int i = 0; i < n; i++){
            char c1 = a.charAt(i);
            char c2 = b.charAt(i);

            if(c1 != '-' && c2 != '-'){
                score += m.getSubScore(c1,c2);
                inGap1 = false;
                inGap2 = false;

            }
            else if(c1 == '-'&& c2 != '-' ){
                score += inGap1 ? gapExtend : gapOpen + gapExtend;
                inGap1 = true;
                inGap2 = false;
            }
            else if(c1 != '-'&& c2 == '-' ){
                score += inGap2 ? gapExtend : gapOpen + gapExtend;
                inGap1 = false;
                inGap2 = true;
            }
            else{
                throw new IllegalArgumentException("Invalid column '--' at i: " + i);
            }
        }
        return score;
    }


    public String[] getNonPaddedAlignmenlts(String seqA, String seqB){
        int start = 0;
        int end = 0;
        int length = seqA.length();

        for(int i = 0; i < length; i++){
            if(seqA.charAt(i) != '-' && seqB.charAt(i) != '-'){start = i; break;}
        }
        for(int i = length -1; i >= 0; i--){
            if(seqB.charAt(i) != '-' && seqA.charAt(i) != '-'){end = i; break;}
        }
        seqA = seqA.substring(start, end + 1);
        seqB = seqB.substring(start, end + 1);
        String[] seqs = new String[2];
        seqs[0] = seqA;
        seqs[1] = seqB;
        return seqs;
    }
}