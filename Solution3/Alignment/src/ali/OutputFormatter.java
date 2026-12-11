package ali;

import java.io.File;
import java.io.FileWriter;
import java.io.IOException;
import java.io.PrintWriter;
import java.util.HashSet;
import java.util.Set;
import java.awt.*;
import java.awt.image.BufferedImage;
import javax.imageio.ImageIO;


public class OutputFormatter {
    public OutputFormatter() {
    }

    private void printScores(AlignmentResult result) {
        String id1 = result.getId1();
        String id2 = result.getId2();
        double score = result.getScore();
        String formattedScore = String.format("%.4f", score);
        System.out.println(id1 + " " + id2 + " " + formattedScore);
    }

    private void printAli(AlignmentResult result) {
        String id1 = result.getId1();
        String id2 = result.getId2();
        double score = result.getScore();
        String formattedScore = String.format("%.4f", score);
        String seq1 = result.getAlignedSequence1();
        String seq2 = result.getAlignedSequence2();
        System.out.println(">" + id1 + " " + id2 + " " + formattedScore);
        System.out.println(id1 + ": " + seq1);
        System.out.println(id2 + ": " + seq2);
    }

    private void printHtml(AlignmentResult result, int width) {
        String id1 = result.getId1();
        String id2 = result.getId2();
        String seq1 = result.getAlignedSequence1();
        String seq2 = result.getAlignedSequence2();
        double score = result.getScore();

        int matches = 0, gaps = 0, length = seq1.length();

        for (int i = 0; i < length; i++) {
            if (seq1.charAt(i) == seq2.charAt(i)) matches++;
            if (seq1.charAt(i) == '-' || seq2.charAt(i) == '-') gaps++;
        }
        double identity = (double) matches / length * 100; // Prozent identische Positionen

        StringBuilder sb = new StringBuilder();
        sb.append("<div class='alignment'><pre>");
        sb.append(String.format("<span class='score'>Score: %.4f</span>\n\n", score)); //float mit 4 nachkommstellen
        sb.append(String.format("<span class='stats'>Identity: %.1f%% | Matches: %d | Gaps: %d | Length: %d</span>\n\n", identity, matches, gaps, length));

        int len = seq1.length();
        for (int i = 0; i < len; i += width) {
            int end = Math.min(i + width, len);
            int start = i + 1;
            int chunkLen = end - i;
            int padding = chunkLen - String.valueOf(start).length() - String.valueOf(end).length(); // berechnet wie viele leerzeichen zwischen den Positonszeilen sein müssen

            // positionszeile
            sb.append(String.format("<span class='pos'>%-15s%d%s%d</span>\n", // den String linksbündig auf 15 Zeichen auffüllen
                    "Position:", start,
                    " ".repeat(Math.max(1, padding)),
                    end));

            // Sequenz 1
            sb.append(String.format("%-15s", id1));
            for (int j = i; j < end; j++) {
                char c1 = seq1.charAt(j);
                char c2 = seq2.charAt(j);
                if (c1 == '-' || c2 == '-') {
                    sb.append(String.format("<span class='gap'>%c</span>", c1));
                } else if (c1 == c2) {
                    sb.append(String.format("<span class='match'>%c</span>", c1));
                } else {
                    sb.append(String.format("<span class='mismatch'>%c</span>", c1));
                }
            }

            // Sequenz 2
            sb.append(String.format("\n%-15s", id2));
            for (int j = i; j < end; j++) {
                char c1 = seq1.charAt(j);
                char c2 = seq2.charAt(j);
                if (c1 == '-' || c2 == '-') {
                    sb.append(String.format("<span class='gap'>%c</span>", c2));
                } else if (c1 == c2) {
                    sb.append(String.format("<span class='match'>%c</span>", c2));
                } else {
                    sb.append(String.format("<span class='mismatch'>%c</span>", c2));
                }
            }
            sb.append("\n\n");
        }

        sb.append("</pre></div>");
        System.out.println(sb.toString());
    }

    private void writeMatrixHtmlFile(AlignmentResult result, String dpMatrixdir) throws IOException {
        if (result.getMatrixA() == null) return;

        //Alle Traceback Kordinaten in ein Set, für schnelles prüfen
        Set<String> pathSet = new HashSet<>();
        if (result.getTracebackPath() != null) {
            for (int[] pos : result.getTracebackPath()) {
                pathSet.add(String.valueOf(pos[0]) + ',' + String.valueOf(pos[1]));
            }
        }

        String path = dpMatrixdir + File.separator + result.getId1() + "_" + result.getId2() + "_matrices.html";
        String seq1 = result.getAlignedSequence1().replace("-", "");
        String seq2 = result.getAlignedSequence2().replace("-", "");

        try (PrintWriter pw = new PrintWriter(new FileWriter(path))) {
            pw.println("""
                                <!DOCTYPE html><html><head><meta charset='utf-8'>
                                <style>
                                   .matrix-container { background-color: #c8c0b4; border-radius: 10px; padding: 20px; margin: 20px 0; overflow-x: auto; }
                                    h2 { color: #100C0D; margin: 0 0 10px 0; }
                                    table { border-collapse: collapse; font-size: 12px; color: #100C0D; font-family: Arial, sans-serif; }
                                    td, th { border: 1px solid #aaa; padding: 4px 8px; text-align: right; min-width: 50px; }
                                    th { background: #b0a898; font-weight: bold; }
                                    td { background: #c8c0b4; }
                                    .path { background: #2d6a2d; color: white; font-weight: bold; }
                                </style>
                    """);

            pw.println("<div class='matrix-container'><h2>DP Matrix A</h2>");
            writeMatrixHtml(pw, result.getMatrixA(), seq1, seq2, pathSet);

            if (result.getMatrixI() != null) {
                pw.println("<h2>DP Matrix I</h2>");
                writeMatrixHtml(pw, result.getMatrixI(), seq1, seq2, pathSet);
                pw.println("<h2>DP Matrix D</h2>");
                writeMatrixHtml(pw, result.getMatrixD(), seq1, seq2, pathSet);
            }
            pw.println("</body></html>");
        }
    }

    private void writeMatrixHtml(PrintWriter pw, double[][] matrix, String seq1, String seq2, Set<String> pathSet) {
        pw.println("<table>");
        pw.print("<tr><th></th><th>-</th>");

        //erstellt Kopfzeile
        for (char c : seq2.toCharArray()) {
            pw.print("<th>" + c + "</th>");
        }
        pw.println("</tr>");

        //über alle Zeilen iterieren
        for (int i = 0; i < matrix.length; i++) {
            pw.print("<tr>");
            pw.print("<th>" + (i == 0 ? "-" : String.valueOf(seq1.charAt(i - 1))) + "</th>"); //erste zelle Gap oder Buchstabe

            for (int j = 0; j < matrix[i].length; j++) {
                String cssClass = pathSet.contains(i + "," + j) ? " class='path'" : ""; // grün wenn auf tracebackpfad
                pw.print("<td" + cssClass + ">" +
                        String.format("%.1f", matrix[i][j]) + "</td>"); // Zelle schreiben mit einer nachkommastelle
            }
            pw.println("</tr>");
        }
        pw.println("</table>");
    }

    private void writeMatrixText(PrintWriter pw, double[][] matrix, String seq1, String seq2, String title) {
        pw.println(title + ":");

        pw.print("\t-");
        for (char c : seq2.toCharArray()) {
            pw.print("\t" + c);
        }
        pw.println();
        for (int i = 0; i < matrix.length; i++) {
            if (i == 0) {
                pw.print("-");
            } else {
                pw.print(seq1.charAt(i - 1));
            }
            for (int j = 0; j < matrix[i].length; j++) {
                pw.print("\t" + String.format("%.2f", matrix[i][j]));
            }
            pw.println();
        }
    }

    private void writeMatrixTextFile(AlignmentResult result, String dpMatrixDir) throws IOException {
        if (result.getMatrixA() == null) {
            return;
        }
        if (result.getAlignedSequence1() == null) return;

        String path = dpMatrixDir + File.separator + result.getId1() + "_" + result.getId2() + "_matrices.txt";
        String seq1 = result.getAlignedSequence1().replace("-", "");
        String seq2 = result.getAlignedSequence2().replace("-", "");
        try (PrintWriter pw = new PrintWriter(new FileWriter(path))) {
            writeMatrixText(pw, result.getMatrixA(), seq1, seq2, "Matrix");
            if (result.getMatrixI() != null) {
                pw.println();
                writeMatrixText(pw, result.getMatrixI(), seq1, seq2, "Matrix I");
                pw.println();
                writeMatrixText(pw, result.getMatrixD(), seq1, seq2, "Matrix D");
            }
        }

        writeMatrixHtmlFile(result, dpMatrixDir);
    }

    public void print(AlignmentResult result, String format, String dpMatrixDir, int width) throws IOException {
        switch (format) {
            case "scores":
                printScores(result);
                break;
            case "ali":
                printAli(result);
                break;
            case "html":
                printHtml(result, width);
                break;
        }
        if (dpMatrixDir != null) {
            writeMatrixTextFile(result, dpMatrixDir);
        }
    }

    public void printValidation(AlignmentResult result, String ref1, String ref2) {
        String id1 = result.getId1();
        String id2 = result.getId2();
        String formattedScore = String.format("%.4f", result.getScore());

        System.out.println(">" + id1 + "_" + id2 + " " + formattedScore);
        System.out.println(id1 + ": " + result.getAlignedSequence1());
        System.out.println(id2 + ": " + result.getAlignedSequence2());
        System.out.println(id1 + ": " + ref1);
        System.out.println(id2 + ": " + ref2);
    }

    public static void printFixedPointHeatmapPng(double[][] scores, String outputFile, java.util.List<int[]> tracebackPath) throws Exception {
        int rows = scores.length;
        int cols = scores[0].length;
        int cell = 6;
        int margin = 20;

        double min = Double.MAX_VALUE, max = -Double.MAX_VALUE;
        for (double[] row : scores)
            for (double v : row) { min = Math.min(min, v); max = Math.max(max, v); }

        // TracebackPfad in boolean Matrix
        boolean[][] bestPath = new boolean[rows][cols];
        if (tracebackPath != null)
            for (int[] pos : tracebackPath)
                if (pos[0] < rows && pos[1] < cols)
                    bestPath[pos[0]][pos[1]] = true;

        int w = cols * cell + 2 * margin; // Bildbreite: Spalten × Zellgröße + 2× Rand
        int h = rows * cell + 2 * margin; // Bildhöhe: Zeilen × Zellgröße + 2× Rand
        BufferedImage img = new BufferedImage(w, h, BufferedImage.TYPE_INT_RGB);
        Graphics2D g = img.createGraphics();
        g.setColor(Color.WHITE);
        g.fillRect(0, 0, w, h);

        double cutoff = 0.75;

        for (int i = 0; i < rows; i++) {
            for (int j = 0; j < cols; j++) {
                double norm = (max == min) ? 0.5 : (scores[i][j] - min) / (max - min); // Normalisierung von 0,0 bis 1,0
                Color color;
                if (norm < cutoff) {
                    color = new Color(170, 170, 170); //grau
                } else {
                    double t = (norm - cutoff) / (1.0 - cutoff); // nur interessanter Farbenbereich
                    color = new Color((int)(5 + t*220), (int)(30 + t*225), (int)(140 - t*130)); // bei t = 0 dunkelblau, bei t = 1 helles Gelb
                }
                g.setColor(color);
                g.fillRect(margin + j*cell, margin + i*cell, cell, cell);
            }
        }

        g.setColor(new Color(200, 40, 40));
        for (int i = 0; i < rows; i++)
            for (int j = 0; j < cols; j++)
                if (bestPath[i][j])
                    g.fillRect(margin + j*cell, margin + i*cell, cell, cell);

        g.dispose();
        ImageIO.write(img, "png", new File(outputFile));
    }
}

