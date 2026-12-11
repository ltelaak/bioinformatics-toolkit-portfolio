package validation;

import common.FileIO.SecLibParser;
import common.SequenceData.ProteinRecord;
import picocli.CommandLine;
import picocli.CommandLine.Command;
import picocli.CommandLine.Option;

import java.io.FileWriter;
import java.io.IOException;
import java.io.PrintWriter;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;

@Command(name = "validateGor", mixinStandardHelpOptions = true,
    description = "Validiert unsere prediction gegen eine Referenz")


public class Validator implements Runnable {
    private static final String COLOR_H = "#C084FC";
    private static final String COLOR_E = "#ffcb2f";
    private static final String COLOR_C = "#D1D5DB";
    private static final String COLOR_COIL_PLOT = "#7a8190";


    @Option(names = "-p", required = true, description = "pfad zur prediction file")
    private String predictionPath;

    @Option(names = "-r", required = true, description = "Pad zur referenz")
    private String refPath;

    @Option(names = "-s", required = true, description = "Pfad zum summary output")
    private String sumPath;

    @Option(names = "-d", required = true, description = "Pfad zum detailed output")
    private String detailedPath;

    @Option(names = "-f", required = true, description= "Output format: txt oder html")
    private String format;

    @Override
    public void run() {

        if (!format.equals("txt") && !format.equals("html")) {
            throw new RuntimeException("Format value should equal either txt or html!");
        }
        
        
        try {
            List<ProteinRecord> observed = SecLibParser.parse(refPath);//liest referenz seclib
            Map<String, String[]> predicted = PrdReader.parse(predictionPath);//liest prd file mit allem inhalt
            int[] totalcounts = new int[6];//für q3
            
            List<Double> q3List = new ArrayList<>();
            List<Double> qHList = new ArrayList<>();
            List<Double> qEList = new ArrayList<>();
            List<Double> qCList = new ArrayList<>();
            List<Double> sovList = new ArrayList<>();
            List<Double> sovHList = new ArrayList<>();
            List<Double> sovEList = new ArrayList<>();
            List<Double> sovCList = new ArrayList<>();

            List<String> idList = new ArrayList<>();
            List<String> seqList = new ArrayList<>();
            List<String> predList = new ArrayList<>();
            List<String> obsList = new ArrayList<>();

            List<String> phList = new ArrayList<>();
            List<String> peList = new ArrayList<>();
            List<String> pcList = new ArrayList<>();


            for (ProteinRecord record : observed) {
                String[] arrayPred = predicted.get(record.getId());//gibt den predicted SS String für diese ID zurück, also die PS-Zeile aus der .prd Datei.
                if (arrayPred == null) {
                    continue;
                }
                String pred=arrayPred[0];//das gibt die SS wieder der prediction
                

                String obs = record.getSekStructure();//SS der referenz

                //Speichert die ids, sequenz, predictedSS und echte SS


                int[] counts = Q3Calc.compute(obs, pred);
                

                double[] sov = SOVCalc.computeSOV(obs, pred);

                //Pro protein scores für Detailed
                int total = counts[3] + counts[4] + counts[5];
                if (total ==0)
                    continue;
                idList.add(record.getId());
                seqList.add(record.getSequence());
                predList.add(pred);
                obsList.add(obs);
                
                //probabilities
                phList.add(arrayPred[1]);
                pcList.add(arrayPred[3]);
                peList.add(arrayPred[2]);

                

                q3List.add(total > 0 ? 100.0 * (counts[0] + counts[1] + counts[2]) / total : 0);
                qHList.add(counts[3] > 0 ? 100.0 * counts[0] / counts[3] : 0);
                qEList.add(counts[4] > 0 ? 100.0 * counts[1] / counts[4] : 0);
                qCList.add(counts[5] > 0 ? 100.0 * counts[2] / counts[5] : 0);
                sovList.add(sov[1] > 0 ? 100.0 * sov[0] / sov[1] : 0);
                sovHList.add(sov[3] > 0 ? 100.0 * sov[2] / sov[3] : 0);
                sovEList.add(sov[5] > 0 ? 100.0 * sov[4] / sov[5] : 0);
                sovCList.add(sov[7] > 0 ? 100.0 * sov[6] / sov[7] : 0);
            }
            if (format.equals("html")){
            printHTML(idList,seqList,predList,obsList,q3List,qHList,qEList,qCList,sovList,sovHList,sovEList,sovCList,
                phList,peList,pcList);//ändert nur ausgabe. verwendet berechnungen von oben
            //summary für plots falls html
            PrintWriter pw2 = new PrintWriter(new FileWriter(sumPath));
            String[] names = {"Q3", "QH", "QE", "QC", "SOV", "SOV_H", "SOV_E", "SOV_C"};
            List<List<Double>> allLists = List.of(q3List, qHList, qEList, qCList, sovList, sovHList, sovEList, sovCList);
            pw2.println("Score    Mean     StdDev   Min      Max      Median   Q5       Q95");
            for (int i = 0; i < names.length; i++) {
                double[] stats = computestatistics(allLists.get(i));
                pw2.printf("%-8s %.1f     %.1f     %.1f     %.1f     %.1f     %.1f     %.1f%n",
                        names[i], stats[0], stats[3], stats[1], stats[2], stats[4], stats[5], stats[6]);

            }
            pw2.close();
            }

            else{


            //detailed
            PrintWriter pw = new PrintWriter(new FileWriter(detailedPath));
            for (int i = 0; i < idList.size(); i++) {
                pw.printf(">%s %.1f %.1f %.1f %.1f %.1f %.1f %.1f %.1f%n",
                        idList.get(i), q3List.get(i), sovList.get(i),
                        qHList.get(i), qEList.get(i), qCList.get(i),
                        sovHList.get(i), sovEList.get(i), sovCList.get(i));
                pw.println("AS " + seqList.get(i));
                pw.println("PS " + predList.get(i));
                pw.println("SS " + obsList.get(i));
            }
            pw.close();

            //summary also alle scores summarized
            PrintWriter pw2 = new PrintWriter(new FileWriter(sumPath));
            String[] names = {"Q3", "QH", "QE", "QC", "SOV", "SOV_H", "SOV_E", "SOV_C"};
            List<List<Double>> allLists = List.of(q3List, qHList, qEList, qCList, sovList, sovHList, sovEList, sovCList);
            pw2.println("Score    Mean     StdDev   Min      Max      Median   Q5       Q95");
            for (int i = 0; i < names.length; i++) {
                double[] stats = computestatistics(allLists.get(i));
                pw2.printf("%-8s %.1f     %.1f     %.1f     %.1f     %.1f     %.1f     %.1f%n",
                        names[i], stats[0], stats[3], stats[1], stats[2], stats[4], stats[5], stats[6]);

            }
            pw2.close();
        }


        } catch (IOException e) {
            throw new RuntimeException(e);
        }
    }

    private static void printHTML(List<String> idList, List<String> seqList,List<String> 
        predList, List<String> obsList,List<Double> q3List, List<Double> qHList, List<Double> 
        qEList, List<Double> qCList,List<Double> sovList, List<Double> sovHList, List<Double> 
        sovEList, List<Double> sovCList,List<String> phList,List<String> peList,List<String> pcList){
        System.out.println("<!DOCTYPE html><html><head>");
        System.out.println("<link rel=\"stylesheet\" href=\"default.css\">");
        System.out.println("<script src=\"https://chemapps.stolaf.edu/jmol/jsmol/JSmol.min.js\"></script>");//im header, damit es früher gelesen wird und jmol verfügbar macht
        System.out.println("<title>GOR Validation</title>");
        System.out.println("</head><body>");//schließt header


        //summary
        System.out.println("<div class=\"header\"><h1>GOR Validation Summary</h1></div>");//nimmt design aus css wo header ist
        System.out.println("<div class=\"main\">");
        System.out.println("Fügen sie hier den Plot ein");

        System.out.println("</div>");
       

        //detailed
        System.out.println("<div class=\"header\"><h1>GOR Validation Detailed</h1></div>");

        //sortierung(q3 und sov)
        System.out.println("<div class=\"navigation\"><b>Sort by: </b>");
        System.out.println("<button onclick=\"sortProteins('q3',false)\">Q3 desc</button> ");//ruft javascript unten auf
        System.out.println("<button onclick=\"sortProteins('q3',true)\">Q3 asc</button> ");
        System.out.println("<button onclick=\"sortProteins('sov',false)\">SOV desc</button> ");
        System.out.println("<button onclick=\"sortProteins('sov',true)\">SOV asc</button>");
        System.out.println("</div>");
        System.out.println("<div id=\"detailed-container\">");

        for(int i=0;i<Math.min(idList.size(),100);i++){//max 100 proteine sonst stürtzt website ab
            String seq = seqList.get(i);
            String pred = predList.get(i);
            String obs = obsList.get(i);
            int len = seq.length();
            int chunkSize = 58;

            System.out.printf("<div class=\"main\" data-q3=\"%.4f\" data-sov=\"%.4f\">%n", q3List.get(i), sovList.get(i));//q3 und sov als html werte für sortproteins


            System.out.println("<div class=\"gor-result\">");
            //sucht pdb id aus header (wenn nicht = null)
            String id = idList.get(i);
            boolean hasPdb = id.length() >= 6 && id.charAt(4) == '_';//ids im format 1B9C_A --> filtert für pdb id, chain wird auch gespeichert
            String pdbId = hasPdb ? id.substring(0, 4).toUpperCase() : null;
            String chain = hasPdb ? id.substring(5, 6) : null;

            System.out.printf("<h3>&gt;%s &nbsp; Q3: %.2f &nbsp; SOV: %.2f &nbsp; QH: %.2f &nbsp; QE: %.2f &nbsp; QC: %.2f &nbsp; SOV_H: %.2f &nbsp; SOV_E: %.2f &nbsp; SOV_C: %.2f</h3>%n",
            idList.get(i), q3List.get(i), sovList.get(i), qHList.get(i), qEList.get(i), qCList.get(i), sovHList.get(i), sovEList.get(i), sovCList.get(i));
            //Button für sekstructure
            // Falsch vorhergesagte Positionen berechnen
            StringBuilder wrongPos = new StringBuilder("[");
            boolean first = true;
            for (int j = 0; j < Math.min(pred.length(), obs.length()); j++) {
                char p = pred.charAt(j);
                char o = obs.charAt(j);
                if (p != '-' && o != '-' && p != o) {
                   if (!first) wrongPos.append(",");
                    wrongPos.append(j + 1);
                    first = false;
                }
            }
            wrongPos.append("]");

            if (hasPdb) {
            System.out.printf(
"<button style=\"margin-top:15px;margin-bottom:15px;\" onclick=\"showStructure('%s','%s','viewer-%d',%s)\">Show 3D Structure (Fehler in Blau)</button>%n",
pdbId, chain, i, wrongPos.toString());
            System.out.printf("<div id=\"viewer-%d\" style=\"display:none;width:600px;height:400px;margin:10px auto;\"></div>%n", i);//auto für zentrierung
            
        }
        //chunking methode damit es sich anpasst data-w als tatsächliche breiet, data fw als volle breite --> eingabe für scalechunks zum anpassen
            for (int start = 0; start < len; start += chunkSize) {
            int end = Math.min(start + chunkSize, len);
            int naturalWidth = (end - start) * 24 + 35;
            int fullWidth = chunkSize * 24 + 35;
            System.out.printf("<div class=\"chunk-wrapper\" data-w=\"%d\" data-fw=\"%d\">%n", naturalWidth, fullWidth);


            System.out.println("<table class=\"seq-table\"><tbody>");

            System.out.print("<tr><td>AS</td>");//sequenz
            for (int j = start; j < end; j++) {
                System.out.printf("<td style=\"background-color:%s\">%c</td>", "#FFFFFF", seq.charAt(j));//AS sequenz soll farbneutral sein
            }
            System.out.println("</tr>");
        
            System.out.print("<tr><td>PS</td>");//PS zeile mit farbe
            for (int j = start; j < end; j++) {
                char psChar = (j < pred.length()) ? pred.charAt(j) : '-';
                char ssChar = (j < obs.length()) ? obs.charAt(j) : '-';
                String border = (psChar != ssChar) ? "outline:2px solid red;" : "";
                String fg = (psChar == 'H') ? "color:white;" : "";//H in weiß für PS
                System.out.printf("<td style=\"background-color:%s;%s%s\">%c</td>", ssColor(psChar), border, fg, psChar);
            }
            System.out.println("</tr>");

            System.out.print("<tr><td>SS</td>");
            for (int j = start; j < end; j++) {
                char ssChar = (j < obs.length()) ? obs.charAt(j) : '-';
                String fgSS = (ssChar == 'H') ? "color:white;" : "";//H in weißß für SS
                System.out.printf("<td style=\"background-color:%s;%s\">%c</td>", ssColor(ssChar), fgSS, ssChar);
            }
            System.out.println("</tr>");
        
            System.out.println("</tbody></table>");

            //probabilities für jede id-->ähnlich zu predict
            if (phList.get(i) != null) {
            int leftMargin = 35;
            int plotHeight = 90;
            int svgHeight = 120;
            int width = (end - start) * 24 + leftMargin;
            String ph = phList.get(i);
            String pe = peList.get(i);
            String pc = pcList.get(i);
            String[] confStrings = {ph, pe, pc};
            String[] colors = {COLOR_H,COLOR_E,COLOR_COIL_PLOT};

            System.out.printf("<svg width=\"%d\" height=\"%d\" style=\"display:block;margin:10px 0;\">%n", width, svgHeight);
            // Achsen
            System.out.printf("<line x1=\"%d\" y1=\"10\" x2=\"%d\" y2=\"%d\" stroke=\"#666\" stroke-width=\"1\"/>%n", leftMargin, leftMargin, 10 + plotHeight);
            System.out.printf("<line x1=\"%d\" y1=\"%d\" x2=\"%d\" y2=\"%d\" stroke=\"#666\" stroke-width=\"1\"/>%n", leftMargin, 10 + plotHeight, width, 10 + plotHeight);
            // Y-Labels
            for (int v = 0; v <= 9; v += 3) {
                int y = 10 + plotHeight - (int)(v * plotHeight / 9.0);
                System.out.printf("<text x=\"%d\" y=\"%d\" font-size=\"10\" text-anchor=\"end\" fill=\"#333\">%d</text>%n", leftMargin - 2, y + 3, v);
            }
            // X-Labels
            for (int j = start; j < end; j += 10) {
                int x = leftMargin + (j - start) * 24 + 2;
                System.out.printf("<line x1=\"%d\" y1=\"%d\" x2=\"%d\" y2=\"%d\" stroke=\"#666\" stroke-width=\"1\"/>%n", x, 10 + plotHeight, x, 10 + plotHeight + 4);
                System.out.printf("<text x=\"%d\" y=\"%d\" font-size=\"10\" text-anchor=\"middle\" fill=\"#333\">%d</text>%n", x, 10 + plotHeight + 13, j);
            }
            //gridlines
            // Gridlines bei 3, 6, 9
            for (int v : new int[]{3, 6, 9}) {
                int y = 10 + plotHeight - (int)(v * plotHeight / 9.0);
                System.out.printf("<line x1=\"%d\" y1=\"%d\" x2=\"%d\" y2=\"%d\" stroke=\"#999\" stroke-width=\"0.5\" stroke-dasharray=\"4,3\" opacity=\"0.5\"/>%n",
                    leftMargin, y, width, y);
            }

            // Polylines
            for (int stateIdx = 0; stateIdx < 3; stateIdx++) {
                StringBuilder points = new StringBuilder();
                for (int j = start; j < end; j++) {
                    if (j >= confStrings[stateIdx].length()) continue;
                    char c = confStrings[stateIdx].charAt(j);
                    if (c == '-') continue;
                    int val = c - '0';
                    int x = leftMargin + (j - start) * 24 + 2;
                    int y = 10 + plotHeight - (int)(val * plotHeight / 9.0);
                    points.append(x).append(",").append(y).append(" ");
                }
                System.out.printf("<polyline points=\"%s\" fill=\"none\" stroke=\"%s\" stroke-width=\"2.0\"/>%n", points.toString().trim(), colors[stateIdx]);
            }
            System.out.println("</svg>");
            //legende
            System.out.println("<div style=\"font-size:11px;margin:-12px 0 8px 35px;display:flex;gap:16px;\">");
            System.out.println("  <span><span style=\"display:inline-block;width:14px;height:10px;background:" + COLOR_H + ";margin-right:4px;\"></span>Helix (H)</span>");
            System.out.println("  <span><span style=\"display:inline-block;width:14px;height:10px;background:" + COLOR_E + ";margin-right:4px;\"></span>Sheet (E)</span>");
            System.out.println("  <span><span style=\"display:inline-block;width:14px;height:10px;background:" + COLOR_COIL_PLOT + ";margin-right:4px;\"></span>Coil (C)</span>");

            System.out.println("</div>");


        }
        System.out.println("</div>"); 



        }
        System.out.println("</div>");
        System.out.println("</div>");

        }
        System.out.println("</div>"); // FUNKTIONEN

        System.out.println("<script>");
        System.out.println("function sortProteins(key, asc) {");
        System.out.println("  const c = document.getElementById('detailed-container');");
        System.out.println("  const divs = Array.from(c.children);");
        System.out.println("  divs.sort((a,b) => asc ? parseFloat(a.dataset[key]) - parseFloat(b.dataset[key]) : parseFloat(b.dataset[key]) - parseFloat(a.dataset[key]));");
        System.out.println("  divs.forEach(d => c.appendChild(d));");
        System.out.println("}");
        System.out.println("function showStructure(pdbId, chain, divId, wrongPos) {");
        System.out.println("  var div = document.getElementById(divId);");
        System.out.println("  if (div.style.display === 'none') {");
        System.out.println("    div.style.display = 'block';");
        System.out.println("    if (!div.dataset.loaded) {");

        System.out.println("      var script = 'load https://files.rcsb.org/download/' + pdbId + '.pdb;';");
        System.out.println("      script += ' select :' + chain + '; cartoon only; color structure;';");

        System.out.println("      if (wrongPos && wrongPos.length > 0) {");
        System.out.println("        var sel = wrongPos.map(function(r){ return \"resno=\" + r; }).join(\" or \");");
        System.out.println("        script += ' select (' + sel + ') and :' + chain + '; color blue;';");
        System.out.println("      }");

        System.out.println("      var Info = {");
        System.out.println("        width:600, height:400, use:'HTML5',");
        System.out.println("        j2sPath:'https://chemapps.stolaf.edu/jmol/jsmol/j2s',");
        System.out.println("        script: script");
        System.out.println("      };");

        System.out.println("      div.innerHTML = Jmol.getAppletHtml('app_' + divId.replace(/-/g,'_'), Info);");
        System.out.println("      div.dataset.loaded = 'true';");
        System.out.println("    }");
        System.out.println("  } else {");
        System.out.println("    div.style.display = 'none';");
        System.out.println("  }");
        System.out.println("}");

        //skalierung der breite
        System.out.println("function scaleChunks() {");
        System.out.println("  document.querySelectorAll('.chunk-wrapper').forEach(function(w) {");
        System.out.println("    var natural = parseInt(w.dataset.w);");
        System.out.println("    var available = w.parentElement.clientWidth - 40;");
        System.out.println("    var full = parseInt(w.dataset.fw);");
        System.out.println("    if (natural > 0 && available > 0) { w.style.zoom = available / Math.max(natural, full); }");
        System.out.println("  });");
        System.out.println("}");
        System.out.println("window.addEventListener('load', scaleChunks);");
        System.out.println("window.addEventListener('resize', scaleChunks);");





        System.out.println("</script>");
        


        System.out.println("</body></html>");

    }
    private static String ssColor(char ssChar){
        switch (ssChar){
            case 'H': return COLOR_H;//aus den konstanten oben
            case 'E': return COLOR_E;
            case 'C': return COLOR_C;
            default:  return "#FFFFFF";
    
        }


    }


    

    private static double[] computestatistics(List<Double> values) {
        List<Double> sorted = new ArrayList<>(values);
        Collections.sort(sorted);//sortiert nach größe
        int n = sorted.size();

        double min = sorted.get(0);
        double max = sorted.get(n - 1);

        double sum = 0;
        for (double v : values) {
            sum += v;
        }
        double mean = sum / n;

        double variance = 0;
        for (double v : values) {
            variance += (v - mean) * (v - mean);
        }
        variance /= n;
        double stddev = Math.sqrt(variance);

        double median = sorted.get(sorted.size() / 2);
        double q5 = sorted.get((int) (0.05 * n));//BSP: 513 proteine--> 0.05 *513 --> element an stelle 25
        double q95 = sorted.get((int) (0.95 * n));

        return new double[]{mean, min, max, stddev, median, q5, q95};


    }

    public static void main(String[] args) {
        new CommandLine(new Validator()).execute(args);
    }
}
