package train;

import java.util.List;

import common.*;
import common.Enums.AminoAcid;
import common.Enums.GORMethod;
import common.Enums.SecStructure;
import common.SequenceData.ProteinRecord;


public class GOR1Trainer implements Trainer {

    public TrainedModel train(List<ProteinRecord> records, int halfWindow) {
        TrainedModel model = new TrainedModel(halfWindow, GORMethod.GOR1);
        for (ProteinRecord proteinRecord : records) {
            String seq = proteinRecord.getSequence();//AS sequenz des proteins
            String ss = proteinRecord.getSekStructure();//gibt gesamten sekstruc string wieder
            for (int j = model.getHalfWindow(); j < seq.length() - model.getHalfWindow(); j++) {//iteriert nur von 8 bis -8
                SecStructure status = SecStructure.fromChar(ss.charAt(j));//gibt für eintrag in ss sequenz name der struktur wieder

                for (int m = -model.getHalfWindow(); m <= model.getHalfWindow(); m++) {//nimmt halfwindow als zählparameter
                    int pos = j + m;//aboslute position in der sequenz
                    if (pos < 0 || pos >= seq.length()) {//wir können nicht vor und nach der sequenz suchen
                        continue;

                    }
                    int aaIdx = AminoAcid.getIndex(seq.charAt(pos));
                    if (aaIdx == -1)
                        continue;
                    int[][][] gor1ModelMatrix = model.getGor1ModelMatrix();

                    gor1ModelMatrix[status.ordinal()][aaIdx][m + model.getHalfWindow()]++;//m+8 bringt alles auf array level. pos von 0-16, nicht -8-8

                    model.setGor1ModelMatrix(gor1ModelMatrix);


                }


            }

        }
        return model;

    }

}
