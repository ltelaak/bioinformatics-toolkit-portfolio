package common;

import common.SequenceData.PredictedProteinRecord;

import java.util.ArrayList;
import java.util.List;

public class PredictionResult {
    protected List<PredictedProteinRecord> predictions;

    public PredictionResult() {
        predictions = new ArrayList<>();
    }

    public void printResult(boolean probabilities, String format) {
        if (format.equals("html")) { //immer wenn html gesetzt--> das hier ausgeben
            System.out.println("<!DOCTYPE html><html><head>");
            System.out.println("<link rel=\"stylesheet\" href=\"default.css\">");
            System.out.println("</head><body>");
            System.out.println("<div class=\"header\"><h1>GOR Secondary Structure Prediction</h1>");
            System.out.println("<p>" + predictions.size() + " Protein(s) predicted</p></div>");
            for (PredictedProteinRecord p : predictions) {
                System.out.println("<div class=\"main\">");
                p.printResult(probabilities, format);
                System.out.println("</div>");
            }
            System.out.println("<script>");
            System.out.println("function scaleChunks() {");
            System.out.println("  document.querySelectorAll('.chunk-wrapper').forEach(function(w) {");
            System.out.println("    var natural = parseInt(w.dataset.w);");
            System.out.println("    var full = parseInt(w.dataset.fw);");
            System.out.println("    var available = w.parentElement.clientWidth - 40;");
            System.out.println("    if (natural > 0 && available > 0) { w.style.zoom = available / Math.max(natural, full); }");
            System.out.println("  });");
            System.out.println("}");
            System.out.println("window.addEventListener('load', scaleChunks);");
            System.out.println("window.addEventListener('resize', scaleChunks);");
            System.out.println("</script>");
            System.out.println("</body></html>");


        } else {

            for (PredictedProteinRecord prediction : predictions) {
                prediction.printResult(probabilities, format);
            }
        }
    }

    public void addPrediction(PredictedProteinRecord prediction) {
        predictions.add(prediction);
    }

    public List<PredictedProteinRecord> getPredictions() {
        return predictions;
    }
}
