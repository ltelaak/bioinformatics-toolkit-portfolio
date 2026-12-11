package train;

import java.util.List;

import common.*;
import common.Enums.AminoAcid;
import common.Enums.GORMethod;
import common.Enums.SecStructure;
import common.SequenceData.ProteinRecord;


public class GOR3Trainer implements Trainer {
    public TrainedModel train(List<ProteinRecord> records, int halfWindow) {
        TrainedModel model = new TrainedModel(halfWindow, GORMethod.GOR3);
        for (ProteinRecord proteinRecord : records) {
            String seq = proteinRecord.getSequence();
            String ss = proteinRecord.getSekStructure();
            for (int j = model.getHalfWindow(); j < seq.length() - model.getHalfWindow(); j++) {
                int AACenter = AminoAcid.getIndex(seq.charAt(j));
                if (AACenter == -1) continue;
                SecStructure status = SecStructure.fromChar(ss.charAt(j));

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


