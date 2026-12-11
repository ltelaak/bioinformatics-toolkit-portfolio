package common.FileIO;

import common.TrainedModel;
import common.Enums.GORMethod;

import java.io.BufferedReader;
import java.io.FileReader;
import java.io.IOException;

public class ModelFileReader {
    public static GORMethod parseGORMethod(String modelPath) {
        GORMethod gorMethod = null;
        try {
            BufferedReader br = new BufferedReader(new FileReader(modelPath));
            String line = br.readLine();
            if (line != null && line.startsWith("//")) {
                if (line.contains("3D")) {
                    gorMethod = GORMethod.GOR1;
                } else if (line.contains("4D")) {
                    gorMethod = GORMethod.GOR3;
                } else if (line.contains("6D")) {
                    gorMethod = GORMethod.GOR4;
                } else {
                    gorMethod = GORMethod.GOR5;
                }
            }
            br.close();
        } catch (IOException e) {
            System.out.println(e.toString());
        }
        return gorMethod;
    }

    public static TrainedModel parseModelFile(String modelPath, GORMethod gorMethod, int halfWindow) {
        TrainedModel model = new TrainedModel(halfWindow, gorMethod);
        model.readModelFile(modelPath);
        return model;
    }
}
