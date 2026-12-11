package train;

import common.SequenceData.ProteinRecord;
import common.FileIO.SecLibParser;
import common.TrainedModel;
import common.FileIO.ModelWriter;
import picocli.CommandLine;
import picocli.CommandLine.Option;
import picocli.CommandLine.Command;

import java.util.List;

@Command(name = "train", mixinStandardHelpOptions = true,
    description = "Trainiert ein GOR model")

public class TrainMain implements Runnable {

    @Option(names = "--db", required = true, description = "Pfad zur training file")
    String dbPath;

    @Option(names = "--method", required = true, description = "GOR method: Gor1, Gor3, oder Gor4")
    String method;

    @Option(names = "--model", required = true, description = "Pfad zum model output(trainiertes model)")
    String modelPath;

    @Option(names = "--window-size", required = false, defaultValue = "17", description = "Window size (default liegt bei 17)")
    int windowSize;

    @Override
    public void run() {
        try {
            if (windowSize % 2 == 0 || windowSize <= 0) {
                throw new RuntimeException("Window Size has to be larger than 0 and can't be an even number!");
            }
            int halfWindow = (windowSize - 1) / 2;
            List<ProteinRecord> records = SecLibParser.parse(dbPath);
            Trainer trainer;
            if (method.equals("gor1")) {
                trainer = new GOR1Trainer();
            } else if (method.equals("gor3")) {
                trainer = new GOR3Trainer();
            } else if (method.equals("gor4")) {
                trainer = new GOR4Trainer();

            } else

                throw new IllegalArgumentException("Unbekannte Methode: " + method);

            TrainedModel model = trainer.train(records, halfWindow);
            ModelWriter.write(model, modelPath);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    public static void main(String[] args) {
        new CommandLine(new TrainMain()).execute(args);
    }
}