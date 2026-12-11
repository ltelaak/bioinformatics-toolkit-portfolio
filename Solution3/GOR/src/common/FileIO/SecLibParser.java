package common.FileIO;

import common.SequenceData.PredictedProteinRecord;
import common.SequenceData.ProteinRecord;

import java.util.List;
import java.io.BufferedReader;
import java.io.FileReader;
import java.io.IOException;
import java.util.ArrayList;

public class SecLibParser {

    public static List<ProteinRecord> parse(String filepath) throws IOException {//db parser
        List<ProteinRecord> records = new ArrayList<>();//liste mit ProteinRecord entries
        try {
            String id = null, sequence = null, ss = null;

            BufferedReader br = new BufferedReader(new FileReader(filepath));//reader
            String line;
            while ((line = br.readLine()) != null) {//line als zählvariable(solange nicht null)
                if (line.startsWith(">")) {
                    id = line.substring(1).trim();//> ist id
                } else if (line.startsWith("AS")) {
                    sequence = line.substring(3).trim();//ab 3 ist sequenz

                } else if (line.startsWith("SS")) {
                    ss = line.substring(3).trim();// ab 3 ist sekstruktur
                    records.add(new ProteinRecord(id, sequence, ss));
                }
            }
            br.close();
        } catch (IOException e) {
            System.out.println(e.toString());
        }
        return records;
    }

    public static ArrayList<PredictedProteinRecord> parseForPrediction(String filepath) {//db parser
        ArrayList<PredictedProteinRecord> records = new ArrayList<>();
        try {//liste mit ProteinRecord entries
            String id = null, sequence = null, ss = null;

            BufferedReader br = new BufferedReader(new FileReader(filepath));//reader
            String line;
            while ((line = br.readLine()) != null) {//line als zählvariable(solange nicht null)
                if (line.startsWith(">")) {
                    id = line.substring(1).trim();//> ist id
                } else if (line.startsWith("AS")) {
                    sequence = line.substring(3).trim();//ab 3 ist sequenz
                    records.add(new PredictedProteinRecord(id, sequence));
                }

            }
            br.close();
        } catch (IOException e) {
            System.out.println(e.toString());
        }
        return records;
    }

}
