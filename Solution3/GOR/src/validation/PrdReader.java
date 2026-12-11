package validation;

import java.io.*;
import java.util.*;

public class PrdReader {
    public static Map<String, String[]> parse(String filepath) throws IOException {
        Map<String, String[]> map = new LinkedHashMap<>();//Linked damit die reihenfolge bleibt
        String id = null;
        String[] temp = null;
        try (BufferedReader br = new BufferedReader(new FileReader(filepath))){
            String line;
            while ((line = br.readLine()) != null) {
                if (line.startsWith(">")) {
                    if (id != null) map.put(id, temp);
                    id = line.substring(1).trim();
                    temp = new String[4];
                }
                else if (line.startsWith("PS") && id != null) {
                    temp[0] = line.substring(3).trim();
                }
                else if (line.startsWith("PH") && id != null) {
                    temp[1] = line.substring(3).trim();
                }
                else if (line.startsWith("PE") && id != null) {
                    temp[2] = line.substring(3).trim();
                }
                else if (line.startsWith("PC") && id != null) {
                    temp[3] = line.substring(3).trim();
                }
            }
            if (id != null) map.put(id, temp);//letzte id muss manuell hinzugefügt werden
        }
        return map;


    }
}
