package common.FileIO;

import common.SequenceData.AlignmentData;
import common.SequenceData.PredictedProteinRecord;

import java.io.*;
import java.util.*;

public class MAFReader {
    public static AlignmentData readAlignmentFile(String alnFilepath) throws IOException {
        File file = new File(alnFilepath);
        String id = file.getName().replace(".aln", "");//id ist im dateinamen-->aber ohne .aln
        String Referenzseq = null;
        List<String> homologSequences = new ArrayList<>();
        try (BufferedReader br = new BufferedReader(new FileReader(alnFilepath))) {
            String line;
            while ((line = br.readLine()) != null) {
                line = line.trim();
                if (line.startsWith("AS "))
                    Referenzseq = line.substring(3).trim();
                else if (!line.isEmpty() && !line.startsWith(">") && !line.startsWith("SS")) {//wenn keine id, keine SS, nicht leer, muss es homologseq sein
                    //Holomolog Zeile 1
                    int space = line.indexOf(' ');//sucht leerzeichen
                    if (space >= 0)
                        homologSequences.add(line.substring(space + 1).trim());//hängt seq nach leerzeichen an(ist dann an pos 1 im array)


                }
            }
        }
        return new AlignmentData(id, Referenzseq, homologSequences);
    }

    public static ArrayList<PredictedProteinRecord> readAllAlignmentFile(String folderpath) {
        ArrayList<PredictedProteinRecord> Records = new ArrayList<>();
        try {
            File folder = new File(folderpath);
            File[] files = folder.listFiles((dir, name) -> name.endsWith(".aln"));
            if (files == null) {
                return Records;
            }
            for (File file : files) {
                AlignmentData data = readAlignmentFile(file.getPath());
                if (data != null && data.Reeferenzseq != null) {
                    Records.add(new PredictedProteinRecord(data.id, data.Reeferenzseq));
                }
            }
        } catch (IOException e) {
            System.out.println(e.toString());
        }

        return Records;
    }


}
