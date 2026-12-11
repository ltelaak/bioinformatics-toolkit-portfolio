package predict;

import common.SequenceData.AlignmentData;
import common.*;
import common.FileIO.MAFReader;
import common.Enums.GORMethod;
import common.Enums.SecStructure;
import common.SequenceData.PredictedProteinRecord;

import java.io.IOException;
import java.util.ArrayList;
import java.util.List;

public class GOR5Predictor implements Predictor {
    private TrainedModel iModel;
    private String mafFolderPath; // für die --maf option im stdin (pfad zu allen .aln files)
    private boolean predictWithProbs;

    public GOR5Predictor(TrainedModel iModel, String mafFolderPath, boolean predictWithProbs) {
        this.iModel = iModel;
        this.mafFolderPath = mafFolderPath;
        this.predictWithProbs = predictWithProbs;
    }


    @Override    //läuft nur für ein Proteinrecord-->in predictall wird es dann für alle records ausgeführt
    public void predict(PredictedProteinRecord seqRecord) {//ein Proteinrecord ohne Probabilities(nur id und sequence) oh
        String alnFile = mafFolderPath + "/" + seqRecord.getId() + ".aln";//pfad zur estimmten file
        AlignmentData alignemts;
        try {//da predict aus interface kommt , keine exception
            alignemts = MAFReader.readAlignmentFile(alnFile);
        } catch (IOException e) {
            e.printStackTrace();

            return;
        }
        if (alignemts == null || alignemts.Reeferenzseq == null) {
            return;

        }
        int seqlen = alignemts.Reeferenzseq.length();
        int halfwindow = iModel.getHalfWindow();
        if (seqlen <= 2 * halfwindow) {
            seqRecord.setSekStruc("-".repeat(seqlen));
            return;
        }
        double[][] sumprobs = new double[seqlen - 2 * halfwindow][SecStructure.values().length];//summe aller probabilities über alle sequenzen(referenz+Homologe)(ohne enden)
        //sumProbs[5][0] = 5 + 7 + 1 = 16  ← Summe P(H) an pos 5
        //sumProbs[5][1] = 1 + 2 + 1 = 4  ← Summe P(E)an Pos 5
        //sumProbs[5][2] = 1 + 1 + 8 = 10  ← Summe P(C)an Pos 5
        //→ H gewinnt (16 ist größte Summe)--> im vormat der gor predicter
        List<String> allseqs = new ArrayList<String>();
        allseqs.add(alignemts.Reeferenzseq);
        allseqs.addAll(alignemts.homologSequences);//packt den inhalt der datei(aln) in eine arraylist(durch mafreader)

        for (String seq : allseqs) {
            String ungapped = seq.replace("-", "");//zwischenvariable garantiert ohne gaps
            PredictedProteinRecord temprecord = new PredictedProteinRecord("temp", ungapped);

            if (iModel.getGORMethod().equals(GORMethod.GOR1)) {
                GOR1Predictor gor1Predictor = new GOR1Predictor(iModel, predictWithProbs);//wir brauchen die probabilities für die berechnung
                gor1Predictor.predict(temprecord);

            } else if (iModel.getGORMethod().equals(GORMethod.GOR3)) {
                GOR3Predictor gor3Predictor = new GOR3Predictor(iModel, predictWithProbs);
                gor3Predictor.predict(temprecord);

            } else if (iModel.getGORMethod().equals(GORMethod.GOR4)) {
                GOR4Predictor gor4Predictor = new GOR4Predictor(iModel);
                gor4Predictor.predict(temprecord);

            }

            String[] probs = temprecord.getConfidenceStrings();

            if (probs == null) {
                continue;
            }


            int ungappedpositions = 0;
            for (int alignedpos = 0; alignedpos < seqlen; alignedpos++) {
                if (seq.charAt(alignedpos) == '-') {
                    continue;//bei - wird nicht hochgezählt--> wichtig, dass richtige werte gesetzt werden
                }
                //halfwindow
                if (alignedpos >= halfwindow && alignedpos < seqlen - halfwindow) {
                    String anyprob = probs[0];//probs[0] ist helix probability string, kann auch E sein
                    if (ungappedpositions < anyprob.length() && anyprob.charAt(ungappedpositions) != '-') {//beim anfang und ende ist probh="-"
                        for (SecStructure ss : SecStructure.values()) {
                            sumprobs[alignedpos - halfwindow][ss.ordinal()] += (probs[ss.ordinal()].charAt(ungappedpositions) - '0');//wegen ascci. Sumprobs fügt für die aktuelle sequenz die jeweiligen probs ein
                        }//probs hat alle probability werte der anderen GOR

                    }
                }
                ungappedpositions++;//außerhalb der if clause, da wenn an pos x "-" an probh ist, würden wir nie rauskommen, wenn ungappedpos nicht erhöhnt wird
            }
        }
        StringBuilder predictedSS = new StringBuilder();


        predictedSS.append("-".repeat(halfwindow));//am anfang "-"
        for (int i = 0; i < seqlen - 2 * halfwindow; i++) {//0 index
            double total = sumprobs[i][SecStructure.Helix.ordinal()] + sumprobs[i][SecStructure.Sheet.ordinal()] + sumprobs[i][SecStructure.Coil.ordinal()];

            if (total == 0) {
                predictedSS.append("-");

            } else {
                predictedSS.append(SecStructure.values()[maxValueIndex(sumprobs[i])].toChar());//gibt symbol con Sekstruc wieder für den wert an pos i am größten ist
            }
        }
        predictedSS.append("-".repeat(halfwindow));

        seqRecord.setSekStruc(predictedSS.toString());
        seqRecord.buildConfidences(sumprobs, iModel.getHalfWindow());
    }
}




