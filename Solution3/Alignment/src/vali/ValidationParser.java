package vali;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileReader;
import java.io.IOException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import ali.FileParser;

public class ValidationParser {
    public ValidationParser() {
    }

    private List<String> readLines(File file) throws IOException {
        List<String> lines = new ArrayList<>();
        try (BufferedReader br = new BufferedReader(new FileReader(file))) {
            String line;
            while ((line = br.readLine()) != null) {
                line = line.trim();
                if (!line.isEmpty()) {
                    lines.add(line);
                }
            }
        }
        return lines;
    }

    public List<Map<String, String>> redValidate(File file) throws IOException {
        List<Map<String, String>> content = new ArrayList<>();
        Map<String, String> entry = null;
        int inSeqCounter = 0;

        for (String line : readLines(file)) {
            if (line.startsWith(">")) {
                if (entry != null) {
                    content.add(entry);
                }
                entry = new HashMap<>();
                inSeqCounter = 0;
                String[] parts = line.split("\\s+");
                entry.put("header", parts[0].replace(">", ""));
                //entry.put("id2", parts[1]);
                entry.put("score", parts[parts.length - 1]);
            } else {
                String seq = line.split(":")[1].trim();
                String id = line.split(":")[0].trim();
                if (inSeqCounter == 0) {
                    entry.put("id1", id);
                    entry.put(id + "_pred", seq);
                } else if (inSeqCounter == 1) {
                    entry.put("id2", id);
                    entry.put(id + "_pred", seq);
                } else if (inSeqCounter == 2 || inSeqCounter == 3) {
                    entry.put(id + "_ref", seq);
                }
                inSeqCounter++;
            }
        }
        if (entry != null) {
            content.add(entry);
        }
        return content;
    }
}
