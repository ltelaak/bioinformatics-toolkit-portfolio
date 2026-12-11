package common.FileIO;

import common.SequenceData.PredictedProteinRecord;

import java.io.BufferedReader;
import java.io.FileReader;
import java.util.ArrayList;

public class FastaReader {
    public static ArrayList<PredictedProteinRecord> readFasta(String fastaPath) {
        ArrayList<PredictedProteinRecord> outRecords = new ArrayList<>();
        try {
            BufferedReader br = new BufferedReader(new FileReader(fastaPath));//reader
            String line;
            String currId = "";
            String currSeq = "";
            while ((line = br.readLine()) != null) {
                if (line.startsWith(">")) {
                    currId = line.trim().substring(1);
                } else if (line.trim().isEmpty()) {
                    currId = "";
                } else {
                    currSeq = line.trim();
                    outRecords.add(new PredictedProteinRecord(currId, currSeq));
                    currId = "";
                }
            }
            br.close();
        } catch (Exception e) {
            System.out.println(e.toString());
        }
        return outRecords;
    }
}

