package predict;

import common.*;
import common.FileIO.FastaReader;
import common.FileIO.MAFReader;
import common.FileIO.ModelFileReader;
import common.Enums.GORMethod;
import common.FileIO.SecLibParser;
import common.SequenceData.PredictedProteinRecord;
import picocli.CommandLine;
import picocli.CommandLine.Option;
import picocli.CommandLine.ArgGroup;

import java.io.IOException;
import java.util.ArrayList;
import java.util.Objects;

public class PredictRunner implements Runnable {
    @Option(names = "--postprocessing", required = false)
    private boolean postProcessing;

    @Option(names = "--probabilities", required = false)
    private boolean probabilities;

    @Option(names = "--predict-with-probs", required = false)
    private boolean predictWithProbs;

    @Option(names = "--model", required = true)
    private String modelPath;

    @Option(names = "--format", required = true)
    private String format;

    @ArgGroup(multiplicity = "1")
    private InputGroup input;

    static class InputGroup {
        @Option(names = "--seq")
        private String fastaPath;

        @Option(names = "--maf")
        private String mafPath;
    }

    @Option(names = "--for-validation", required = false)
    private String seclibForValidation;

    @Option(names = "--window-size", required = false, defaultValue = "17")
    private int windowSize;

    public static void main(String[] args) {
        CommandLine.run(new PredictRunner(), args);
    }

    @Override
    public void run() {
        if (!format.equals("txt") && !format.equals("html")) {
            throw new RuntimeException("Format value should equal either txt or html!");
        }
        if (windowSize % 2 == 0 || windowSize <= 0) {
            throw new RuntimeException("Window Size has to be larger than 0 and can't be an even number!");
        }
        int halfWindow = (windowSize - 1) / 2;
        GORMethod gorMethod = ModelFileReader.parseGORMethod(modelPath);
        TrainedModel trainedModel = ModelFileReader.parseModelFile(modelPath, gorMethod, halfWindow);
        Predictor predictor;
        ArrayList<PredictedProteinRecord> sequences;

        if (input.mafPath != null) {
            if (seclibForValidation != null) {
                sequences = SecLibParser.parseForPrediction(seclibForValidation);
            } else {
                sequences = MAFReader.readAllAlignmentFile(input.mafPath);
            }
            predictor = new GOR5Predictor(trainedModel, input.mafPath, predictWithProbs);
        } else {
            if (seclibForValidation != null) {
                sequences = SecLibParser.parseForPrediction(seclibForValidation);
            } else {
                sequences = FastaReader.readFasta(input.fastaPath);
            }
            if (gorMethod == GORMethod.GOR1) {
                predictor = new GOR1Predictor(trainedModel, predictWithProbs);
            } else if (gorMethod == GORMethod.GOR3) {
                predictor = new GOR3Predictor(trainedModel, predictWithProbs);
            } else {
                predictor = new GOR4Predictor(trainedModel);
            }
        }
        PredictionResult predictions = predictor.predictAll(sequences);
        if (postProcessing) {
            PostProcessor.postProcessAll(predictions, halfWindow);
        }
        predictions.printResult(probabilities, format);
    }
}