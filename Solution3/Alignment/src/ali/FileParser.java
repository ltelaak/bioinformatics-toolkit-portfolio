package ali;

import java.io.File;
import java.io.*;
import java.util.*;

public class FileParser {
    public FileParser() {
    }

    public List<Map<String, String>> readPairs(File file) throws IOException {
        List<Map<String, String>> pairs = new ArrayList<>();

        for (String line : readLines(file)) {
            String[] entries = line.split("\\s+"); // theorethisch erweiterbar mit SCOP einträgen aus pairs datei
            Map<String, String> ids = new HashMap<>();
            ids.put("id1", entries[0]);
            ids.put("id2", entries[1]);
            pairs.add(ids);
        }
        return pairs;
    }

    public List<Map<String, String>> readOutfile(File file) throws IOException {
        List<Map<String, String>> outfile = new ArrayList<>();
        Map<String, String> content = null;
        for (String line : readLines(file)) {
            if (line.startsWith(">")) {
                if(content != null && !content.isEmpty()) {
                    outfile.add(content);

                }
                content = new HashMap<>();
                String[] entries = line.split("\\s+");
                content.put("id1", entries[0].replace(">", ""));
                content.put("id2", entries[1]);
                content.put("score", entries[2]);
            } else {
                String[] entries = line.split(":");
                if (entries[0].replace(":", "").equals(content.get("id1"))) {
                    content.put(content.get("id1"), entries[1].replace(" ", ""));
                }
                else if (entries[0].replace(":", "").equals(content.get("id2"))) {
                    content.put(content.get("id2"), entries[1].replace(" ", ""));
                }
            }
        }
        return outfile;
    }

    public Map<String, String> readSeqlib(File file) throws IOException {
        Map<String, String> sequences = new HashMap<>();
        for (String line : readLines(file)) {
            String[] entries = line.split(":");
            sequences.put(entries[0], entries[1]);
        }
        return sequences;
    }

    public List<String> readLines(File file) throws IOException {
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

    public List<Map<String, String>> readBoth(File pairsFile, File seqLibFile) throws IOException {
        List<Map<String, String>> pairs = readPairs(pairsFile);
        Map<String, String> seqs = readSeqlib(seqLibFile);
        for (Map<String, String> pair : pairs) {
            pair.put("seq1", seqs.get(pair.get("id1")));
            pair.put("seq2", seqs.get(pair.get("id2")));
        }
        return pairs;
    }

    public List<Map<String, String>> readReferences(File referenceFile) throws IOException {
        List<Map<String, String>> entries = new ArrayList<>();
        Map<String, String> current = null;

        for (String line : readLines(referenceFile)){
            if (line.startsWith(">")) {
                if(current != null) {
                    entries.add(current);
                }
                current = new HashMap<>();
                String[] parts = line.split("\\s+");
                current.put("id1", parts[0].replace(">", ""));
                current.put("id2", parts[1].replace(" ", ""));
            }
            else{
                String[] parts = line.split(":");
                current.put(parts[0], parts[1].trim().replace("-", "").replace("/", ""));
                current.put(parts[0]+"_ref", parts[1].trim());
            }
        }
        if (current != null) {
            entries.add(current);
        }
        return entries;
    }
    public List<int[]> parseFixedPoints(String input){
        List<int[]> points = new ArrayList<>();
        String[] pairs = input.split(":");
        for (String pair : pairs) {
            String[] numbers = pair.split(",");
            points.add(new int[]{Integer.parseInt(numbers[0]), Integer.parseInt(numbers[1])});
        }
        return points;
    }

}
