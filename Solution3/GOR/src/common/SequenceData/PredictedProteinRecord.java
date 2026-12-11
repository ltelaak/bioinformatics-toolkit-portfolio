package common.SequenceData;

import common.Enums.SecStructure;

import java.util.Arrays;

public class PredictedProteinRecord extends ProteinRecord {
    private String[] confidenceStrings;
    private int[][] stateConfidences;

    public PredictedProteinRecord(String id, String sequence) {
        super(id, sequence);
    }

    public void print_HTML(boolean probabilities) {
        String seq = getSequence();//holt sich die sequence des PredictedProteinrecord
        String ss = getSekStructure();
        int len = seq.length();
        int chunkSize = 58; //Tabelle aufteilen
        System.out.println("<div class=\"gor-result\">");
        System.out.println("<h3>&gt;" + getId() + "</h3>");

        for (int start = 0; start < len; start += chunkSize) {
            int end = Math.min(start + chunkSize, len);
            //chunk anpassung breite
            int naturalWidth = (end - start) * 24 + 35;
            int fullWidth = chunkSize * 24 + 35;
            System.out.printf("<div class=\"chunk-wrapper\" data-w=\"%d\" data-fw=\"%d\">%n", naturalWidth, fullWidth);
            System.out.println("<table class=\"seq-table\"><tbody>");

            System.out.print("<tr><td>AS</td>");
            for (int i = start; i < end; i++) {
                char ssChar = (i < ss.length()) ? ss.charAt(i) : '-';
                String bg = ssColor(ssChar);
                String fg = (ssChar == 'H') ? "white" : "black";
                System.out.printf("<td style=\"background-color:%s;color:%s\">%c</td>", bg, fg, seq.charAt(i));
            }
            System.out.println("</tr>");

            System.out.print("<tr><td>PS</td>");
            for (int i = start; i < end; i++) {
                char ssChar = (i < ss.length()) ? ss.charAt(i) : '-';
                String bg = ssColor(ssChar);
                String fg = (ssChar == 'H') ? "white" : "black";
                System.out.printf("<td style=\"background-color:%s;color:%s\">%c</td>", bg, fg, ssChar);
            }
            System.out.println("</tr>");

            System.out.println("</tbody></table>");

            //Plots für jede zeile sprich chunk
            if (probabilities) {
                int leftMargin = 35;
                int plotHeight = 90;
                int svgHeight = 120;
                int width = (end - start) * 24 + leftMargin;//4 pixel pro AA

                System.out.printf("<svg width=\"%d\" height=\"%d\" style=\"display:block;margin:10px 0;\">%n", width, svgHeight);//nach reihenfolge einsetzten
                System.out.printf("<line x1=\"%d\" y1=\"10\" x2=\"%d\" y2=\"%d\" stroke=\"#666\" stroke-width=\"1\"/>%n", leftMargin, leftMargin, 10 + plotHeight);//Y achse
                System.out.printf("<line x1=\"%d\" y1=\"%d\" x2=\"%d\" y2=\"%d\" stroke=\"#666\" stroke-width=\"1\"/>%n", leftMargin, 10 + plotHeight, width, 10 + plotHeight);//x achse, 10 ist topmargi

                for (int v = 0; v <= 9; v += 3) {
                    int y = 10 + plotHeight - (int) (v * plotHeight / 9.0);
                    System.out.printf("<text x=\"%d\" y=\"%d\" font-size=\"10\" text-anchor=\"end\" fill=\"#333\">%d</text>%n",//y labels
                            leftMargin - 2, y + 3, v);
                }
                for (int i = start; i < end; i += 10) {//x labes
                    int x = leftMargin + (i - start) * 24 + 2;
                    System.out.printf("<line x1=\"%d\" y1=\"%d\" x2=\"%d\" y2=\"%d\" stroke=\"#666\" stroke-width=\"1\"/>%n",
                            x, 10 + plotHeight, x, 10 + plotHeight + 4);
                    System.out.printf("<text x=\"%d\" y=\"%d\" font-size=\"10\" text-anchor=\"middle\" fill=\"#333\">%d</text>%n", x, 10 + plotHeight + 13, i);
                }
                // Gridlines 
                for (int v : new int[]{3, 6, 9}) {
                    int y = 10 + plotHeight - (int) (v * plotHeight / 9.0);
                    System.out.printf("<line x1=\"%d\" y1=\"%d\" x2=\"%d\" y2=\"%d\" stroke=\"#999\" stroke-width=\"0.5\" stroke-dasharray=\"4,3\" opacity=\"0.5\"/>%n",
                            leftMargin, y, width, y);
                }

                String[] colors = {"#C084FC", "#ffcb2f", "#6B7280"};
                int halfwindow = ((len - stateConfidences.length) / 2);
                for (int stateIdx = 0; stateIdx < 3; stateIdx++) {
                    StringBuilder points = new StringBuilder();
                    for (int i = 0; i < stateConfidences.length; i++) {
                        int seqPos = i + halfwindow;
                        if (seqPos < start || seqPos >= end) continue;
                        int x = leftMargin + (seqPos - start) * 24 + 2;
                        int y = 10 + plotHeight - (int) (stateConfidences[i][stateIdx] * plotHeight / 9.0);

                        points.append(x).append(",").append(y).append(" ");
                    }
                    System.out.printf("<polyline points=\"%s\" fill=\"none\" stroke=\"%s\" stroke-width=\"2.0\"/>%n",
                            points.toString().trim(), colors[stateIdx]);
                }

                System.out.println("</svg>");
                // Legende
                System.out.println("<div style=\"font-size:11px;margin:-12px 0 8px 35px;display:flex;gap:16px;\">");
                System.out.println("  <span><span style=\"display:inline-block;width:14px;height:10px;background:#C084FC;margin-right:4px;\"></span>Helix (H)</span>");
                System.out.println("  <span><span style=\"display:inline-block;width:14px;height:10px;background:#ffcb2f;margin-right:4px;\"></span>Sheet (E)</span>");
                System.out.println("  <span><span style=\"display:inline-block;width:14px;height:10px;background:#6B7280;margin-right:4px;\"></span>Coil (C)</span>");
                System.out.println("</div>");

            }
            System.out.println("</div>"); //chunk wrapper
        }
        System.out.println("</div>");
    }

    private static String ssColor(char ssChar) {
        switch (ssChar) {
            case 'H':
                return "#C084FC";
            case 'E':
                return "#ffcb2f";
            case 'C':
                return "#D1D5DB";
            default:
                return "#FFFFFF";
        }

    }

    public void printResult(boolean probabilities, String format) {
        if (format.equals("html")) {
            print_HTML(probabilities);
            return;
        }
        System.out.println(">" + getId());
        System.out.println("AS " + getSequence());
        System.out.println("PS " + getSekStructure());
        if (probabilities) {
            for (int i = 0; i < SecStructure.values().length; i++) {
                if (confidenceStrings != null) {
                    System.out.println("P" + SecStructure.values()[i].toChar() + " " + confidenceStrings[i]);
                } else {
                    System.out.println("P" + SecStructure.values()[i].toChar() + " " + "-".repeat(getSequence().length()));
                }
            }
        }
        System.out.println("");
    }

    public static int[] scaleTo9(double[] arr) {
        double arrSum = Arrays.stream(arr).sum();
        if (arrSum <= 0.0) {
            return new int[]{3, 3, 3}; // fallback
        }

        double[] targets = new double[3];
        int[] base = new int[3];
        double[] frac = new double[3];

        int sumBase = 0;
        for (int i = 0; i < 3; i++) {
            double p = arr[i] / arrSum;        // normalisiert
            targets[i] = 9.0 * p;        // Zielanteil
            base[i] = (int) Math.floor(targets[i]);
            frac[i] = targets[i] - base[i];
            sumBase += base[i];
        }

        int rest = 9 - sumBase;

        for (int k = 0; k < rest; k++) {
            int best = 0;
            for (int i = 1; i < 3; i++) {
                if (frac[i] > frac[best] || (frac[i] == frac[best] && targets[i] > targets[best])) {
                    best = i;
                }
            }
            base[best] += 1;
            frac[best] = -1;
        }
        return base;
    }

    public void buildConfidences(double[][] stateProbabilities, int halfWindow) {
        if (stateProbabilities == null) {
            return;
        }
        this.stateConfidences = new int[stateProbabilities.length][SecStructure.values().length];
        for (int i = 0; i < stateProbabilities.length; i++) {
            this.stateConfidences[i] = scaleTo9(stateProbabilities[i]);
        }
        confidenceStrings = new String[SecStructure.values().length];
        boolean seqTooShort = getSequence().length() < 2 * halfWindow + 1;
        StringBuilder sb;
        for (int stateIdx = 0; stateIdx < confidenceStrings.length; stateIdx++) {
            if (seqTooShort) {
                confidenceStrings[stateIdx] = "-".repeat(getSequence().length());
                continue;
            }
            sb = new StringBuilder();
            sb.append("-".repeat(halfWindow));
            for (int i = 0; i < stateConfidences.length; i++) {
                sb.append(stateConfidences[i][stateIdx]);
            }
            sb.append("-".repeat(halfWindow));
            confidenceStrings[stateIdx] = sb.toString();
        }

    }

    public String[] getConfidenceStrings() {
        return confidenceStrings;
    }

    public boolean hasConfidences() {
        return confidenceStrings != null;
    }

    public int[][] getStateConfidences() {
        return stateConfidences;
    }
}
