package train;

import java.util.List;

import common.*;
import common.Enums.AminoAcid;
import common.Enums.GORMethod;
import common.Enums.SecStructure;
import common.SequenceData.ProteinRecord;

public class GOR4Trainer implements Trainer {
    public TrainedModel train(List<ProteinRecord> records, int halfWindow) {
        TrainedModel model = new TrainedModel(halfWindow, GORMethod.GOR4);
        for (ProteinRecord proteinRecord : records) {
            String seq = proteinRecord.getSequence();
            String ss = proteinRecord.getSekStructure();
            for (int j = model.getHalfWindow(); j < seq.length() - model.getHalfWindow(); j++) {
                int AACenter = AminoAcid.getIndex(seq.charAt(j));
                if (AACenter == -1) continue;
                SecStructure status = SecStructure.fromChar(ss.charAt(j));

                // GOR4: alle Paare (k2, k1) mit k2 < k1 also immer center und ein paar
                for (int k2 = -model.getHalfWindow(); k2 <= model.getHalfWindow(); k2++) {
                    int pos2 = j + k2;
                    if (pos2 < 0 || pos2 >= seq.length()) continue;//nicht davor und danach suchen
                    int AA_links = AminoAcid.getIndex(seq.charAt(pos2));
                    if (AA_links == -1) continue;
                    for (int k1 = k2 + 1; k1 <= model.getHalfWindow(); k1++) {
                        int pos1 = j + k1;
                        if (pos1 < 0 || pos1 >= seq.length()) continue;
                        int AA_rechts = AminoAcid.getIndex(seq.charAt(pos1));
                        if (AA_rechts == -1) continue;
                        int[][][][][][] gor4ModelMatrix = model.getGor4ModelMatrix();
                        gor4ModelMatrix[status.ordinal()][AACenter][AA_links][k2 +
                                model.getHalfWindow()][AA_rechts][k1 + model.getHalfWindow()]++;
                        model.setGor4ModelMatrix(gor4ModelMatrix);
                    }
                }

                // GOR3-Teil: für Matrix4D Abschnitt am Ende
                for (int m = -model.getHalfWindow(); m <= model.getHalfWindow(); m++) {
                    int pos = j + m;
                    if (pos < 0 || pos >= seq.length()) continue;
                    int winowAA = AminoAcid.getIndex(seq.charAt(pos));
                    if (winowAA == -1) continue;
                    int[][][][] gor3ModelMatrix = model.getGor3ModelMatrix();
                    gor3ModelMatrix[status.ordinal()][AACenter][winowAA][m + model.getHalfWindow()]++;
                    model.setGor3ModelMatrix(gor3ModelMatrix);
                }
            }
        }
        return model;
    }
}



//// Matrix6D

//=C,A,A,-8= also: Zentrum A mit coil, linke AA ist A an stelle -8:

//A	0	24	18	23	32	24	21	16	213	11	20	16	21	20	19	22	20 --> wie oft wird gegeben oben, A gezählt an -7 bis  8
//C	0	3	5	6	5	5	4	3	0	5	4	2	1	2	3	3	5 --> wie oft wird gegeben oben , C gezählt an -7 bis 8
//D	0	8	7	13	7	12	15	13	0	22	12	11	9	14	15	12	9
//E	0	13	10	7	7	11	11	13	0	10	5	12	8	17	9	10	14
//F	0	7	5	4	8	3	8	5	0	5	7	5	9	7	11	9	10
//G	0	18	15	16	19	23	18	31	0	22	24	19	26	9	23	14	10
//H	0	7	7	3	2	5	6	4	0	3	8	2	4	4	4	7	7
//I	0	13	10	12	8	12	5	11	0	5	6	9	14	14	14	23	13
//K	0	11	16	14	16	15	9	10	0	9	16	18	11	8	7	6	10
//L	0	24	19	21	22	19	14	9	0	11	14	18	16	32	21	19	16
//M	0	4	1	4	2	7	1	0	0	4	2	2	2	0	4	3	2
//N	0	6	8	13	5	10	12	11	0	11	9	10	11	9	12	7	15
//P	0	5	7	11	9	11	22	16	0	28	17	25	8	10	9	11	18
//Q	0	9	6	10	9	5	6	7	0	6	5	5	11	7	6	8	6
//R	0	10	14	10	12	5	12	9	0	11	10	8	5	10	6	7	15
//S	0	12	10	15	15	12	10	27	0	22	10	17	10	9	14	13	15
//T	0	13	13	12	10	11	19	8	0	12	18	11	14	13	11	9	10
//V	0	18	25	14	15	16	13	9	0	10	13	14	20	19	17	23	14
//W	0	4	5	2	3	0	0	3	0	3	1	3	2	1	2	0	0
//Y	0	4	12	3	7	6	7	8	0	3	12	6	11	8	6	7	4

//=C,A,A,-7=

//A	0	0	22	32	24	30	24	24	210	12	18	28	19	15	23	24	30
//C	0	0	0	4	5	8	2	1	0	4	3	4	1	5	6	2	5
//D	0	0	16	6	12	12	11	11	0	17	17	13	8	9	10	12	9
//E	0	0	6	10	10	6	11	11	0	7	8	7	7	12	13	10	9
//F	0	0	10	13	7	10	10	12	0	5	6	10	4	14	7	6	8
//G	0	0	20	14	17	18	17	27	0	34	29	15	21	14	17	11	15
//H	0	0	3	7	2	3	4	2	0	7	4	4	7	1	1	4	4
//I	0	0	19	14	10	8	19	7	0	4	10	8	14	7	14	13	13
//K	0	0	21	8	9	14	6	10	0	14	14	15	14	12	12	11	12
//L	0	0	14	15	19	17	12	15	0	10	9	10	13	14	11	17	17
//M	0	0	4	2	5	3	7	1	0	6	7	0	4	4	2	2	3
//N	0	0	10	13	8	8	11	9	0	13	10	2	6	13	11	7	12
//P	0	0	11	5	4	7	12	13	0	20	15	27	9	12	8	23	9
//Q	0	0	5	7	6	9	8	9	0	8	4	8	9	5	11	5	5
//R	0	0	4	9	11	11	8	3	0	7	9	9	6	7	6	4	12
//S	0	0	10	14	22	12	10	16	0	17	19	11	17	10	19	17	14
//T	0	0	13	9	11	12	15	13	0	15	9	16	24	17	11	13	16
//V	0	0	14	18	19	13	9	18	0	5	14	19	18	22	16	21	10
//W	0	0	4	3	0	2	1	2	0	3	1	0	0	4	3	3	0
//Y	0	0	4	7	9	7	12	5	0	2	4	3	9	11	8	4	6