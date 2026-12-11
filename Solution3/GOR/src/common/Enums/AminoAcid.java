package common.Enums;

import java.util.ArrayList;
import java.util.Arrays;

public enum AminoAcid {//enums zur übersicht für später
    Ala('A'), Cys('C'), Asp('D'), Glu('E'), Phe('F'),
    Gly('G'), His('H'), Ile('I'), Lys('K'), Leu('L'),
    Met('M'), Asn('N'), Pro('P'), Gln('Q'), Arg('R'),
    Ser('S'), Thr('T'), Val('V'), Trp('W'), Tyr('Y');

    private final char symbol;

    private static int[] CHAR_TO_INDEX = new int[128];

    static {
        Arrays.fill(CHAR_TO_INDEX, -1);

        for (AminoAcid a : AminoAcid.values()) {
            CHAR_TO_INDEX[a.symbol] = a.ordinal();
        }
    }

    AminoAcid(char symbol) { //Aminoacid.Ala.tochar
        this.symbol = symbol;
    }

    public char toChar() {
        return symbol;
    }

    public static AminoAcid fromChar(char c) {
        for (AminoAcid a : values()) {
            if (a.symbol == c) return a;
        }
        return null; // X oder unbekannt --> überspringen 
    }

    public static int getIndex(char c) {
        if (c >= 128) return -1; // Sicherheitscheck, falls exotische Zeichen auftauchen
        return CHAR_TO_INDEX[c];
    }
}
