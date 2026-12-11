package common;

import common.Enums.AminoAcid;
import common.Enums.GORMethod;
import common.Enums.SecStructure;

import java.io.BufferedReader;
import java.io.FileReader;
import java.io.IOException;
import java.util.Arrays;

public class TrainedModel {//einheitlich verwertbar, da GOR1 und GOR3 den selben output haben(3 dim. array)
    private int[][][] gor1ModelMatrix;
    private int[][][][] gor3ModelMatrix;
    private int[][][][][][] gor4ModelMatrix;

    private GORMethod gorMethod;
    private int[] stateCountGOR1;
    private int[][] stateCountGOR3;
    private int[][][] stateCountGOR4;
    private final int halfWindow;
    private final int numStates;
    private final int windowSize;
    private final int numAA;

    public TrainedModel(int halfWindow, GORMethod gorMethod) {
        this.halfWindow = halfWindow;
        this.numStates = SecStructure.values().length;
        this.windowSize = 2 * halfWindow + 1;
        this.numAA = AminoAcid.values().length;
        this.gorMethod = gorMethod;

        if (gorMethod == GORMethod.GOR1) {
            gor1ModelMatrix = new int[this.numStates][this.numAA][this.windowSize];
            stateCountGOR1 = new int[this.numStates];
        } else if (gorMethod == GORMethod.GOR3) {
            gor3ModelMatrix = new int[this.numStates][this.numAA][this.numAA][this.windowSize];
            stateCountGOR3 = new int[this.numStates][this.numAA];
        } else if (gorMethod == GORMethod.GOR4) {
            gor4ModelMatrix = new int[this.numStates][this.numAA][this.numAA][this.windowSize][this.numAA][this.windowSize];
            gor3ModelMatrix = new int[this.numStates][this.numAA][this.numAA][this.windowSize];
        }
    }

    public void readModelFile(String modelPath) {
        if (this.gorMethod == GORMethod.GOR1) {
            try {
                BufferedReader br = new BufferedReader(new FileReader(modelPath));
                readGOR1Model(br);
            } catch (IOException e) {
                System.out.println(e.toString());
            }
        } else if (this.gorMethod == GORMethod.GOR3) {
            try {
                BufferedReader br = new BufferedReader(new FileReader(modelPath));
                readGOR3Model(br);
            } catch (IOException e) {
                System.out.println(e.toString());
            }
        } else if (gorMethod == GORMethod.GOR4) {
            try {
                BufferedReader br = new BufferedReader(new FileReader(modelPath));
                readGOR4Model(br);
            } catch (IOException e) {
                System.out.println(e.toString());
            }
        }
    }

    public void readGOR1Model(BufferedReader br) throws IOException {
        String line;
        int ssIdx = 0;
        while ((line = br.readLine()) != null) { //line als zählvariable(solange nicht null)
            if (line.startsWith("=")) {
                char readState = line.charAt(1);
                SecStructure state = SecStructure.fromChar(readState);
                ssIdx = state.ordinal();
            } else if (line.startsWith("//") || line.trim().isEmpty()) {

            } else {
                int aaIdx = AminoAcid.getIndex(line.charAt(0));
                String[] windowList = line.split("\t");
                if (windowList.length != windowSize + 1) {
                    throw new RuntimeException("Gelesene Matrix Zeile hat nicht windowLength viele Einträge!");
                }
                for (int i = 0; i < this.windowSize; i++) {
                    int currEntry = Integer.parseInt(windowList[i + 1]);
                    gor1ModelMatrix[ssIdx][aaIdx][i] = currEntry;
                }
            }
        }
        br.close();
        calculateStateCount();
    }

    public void readGOR3Model(BufferedReader br) throws IOException {
        String line;
        int ssIdx = 0;
        int centralAAIdx = 0;
        while ((line = br.readLine()) != null) { //line als zählvariable(solange nicht null)
            if (line.startsWith("=")) {
                char readState = line.charAt(3);
                centralAAIdx = AminoAcid.getIndex(line.charAt(1));
                SecStructure state = SecStructure.fromChar(readState);
                ssIdx = state.ordinal();
            } else if (line.startsWith("//") || line.trim().isEmpty()) {

            } else {
                int aaIdx = AminoAcid.getIndex(line.charAt(0));
                String[] windowList = line.split("\t");
                if (windowList.length != windowSize + 1) {
                    throw new RuntimeException("Gelesene Matrix Zeile hat nicht windowLength viele Einträge!");
                }
                for (int i = 0; i < this.windowSize; i++) {
                    int currEntry = Integer.parseInt(windowList[i + 1]);
                    gor3ModelMatrix[ssIdx][centralAAIdx][aaIdx][i] = currEntry;
                }
            }
        }
        br.close();
        calculateStateCount();
    }

    public void readGOR4Model(BufferedReader br) throws IOException {
        String line;
        int ssIdx = 0;
        int centralAAIdx = 0;
        int leftAAIdx = 0;
        int leftAAWindowIdx = 0;
        boolean readGOR4 = false;
        while ((line = br.readLine()) != null) { //line als zählvariable(solange nicht null)
            if (line.startsWith("=")) {
                String[] parts = line.trim().replace("=", "").split(",");
                SecStructure state = SecStructure.fromChar(parts[0].charAt(0));
                ssIdx = state.ordinal();
                AminoAcid centralAA = AminoAcid.fromChar(parts[1].charAt(0));
                centralAAIdx = centralAA.ordinal();
                AminoAcid leftAA = AminoAcid.fromChar(parts[2].charAt(0));
                leftAAIdx = leftAA.ordinal();
                leftAAWindowIdx = Integer.parseInt(parts[3]) + this.halfWindow;
                readGOR4 = true;
            } else if (line.startsWith("//") && !readGOR4) {
                readGOR4 = true;
            } else if (line.startsWith("//") && readGOR4) {
                readGOR3Model(br);
                return;
            } else if (line.trim().isEmpty()) {

            } else {
                char readAA = line.charAt(0);
                AminoAcid rightAA = AminoAcid.fromChar(readAA);
                int rightAAIdx = rightAA.ordinal();
                String[] windowList = line.split("\t");
                if (windowList.length != windowSize + 1) {
                    throw new RuntimeException("Gelesene Matrix Zeile hat nicht windowLength viele Einträge!");
                }
                for (int i = 0; i < this.windowSize; i++) {
                    int currEntry = Integer.parseInt(windowList[i + 1]);
                    gor4ModelMatrix[ssIdx][centralAAIdx][leftAAIdx][leftAAWindowIdx][rightAAIdx][i] = currEntry;
                }
            }
        }
        br.close();
        calculateStateCount();
    }

    public void calculateStateCount() {
        if (gorMethod == GORMethod.GOR1) {
            for (int stateIdx = 0; stateIdx < numStates; stateIdx++) {
                for (int aaIdx = 0; aaIdx < numAA; aaIdx++) {
                    stateCountGOR1[stateIdx] += gor1ModelMatrix[stateIdx][aaIdx][0];
                }
            }
        } else if (gorMethod == GORMethod.GOR3) {
            for (int stateIdx = 0; stateIdx < numStates; stateIdx++) {
                for (int centralAAIdx = 0; centralAAIdx < numAA; centralAAIdx++) {
                    for (int aaIdx = 0; aaIdx < numAA; aaIdx++) {
                        stateCountGOR3[stateIdx][centralAAIdx] += gor3ModelMatrix[stateIdx][centralAAIdx][aaIdx][0];
                    }
                }
            }
        }
    }

    public int calculateStateCountSumGOR1() {
        return Arrays.stream(stateCountGOR1).sum();
    }

    public int calculateStateCountSumGOR3(int centralAAIdx) {
        int sum = 0;
        for (int stateIdx = 0; stateIdx < numStates; stateIdx++) {
            sum += stateCountGOR3[stateIdx][centralAAIdx];
        }
        return sum;
    }

    public double getStateProbabilityGOR1(int stateIdx) {
        return ((double) stateCountGOR1[stateIdx]) / calculateStateCountSumGOR1();
    }

    public double getStateProbabilityGOR3(int stateIdx, int centralAAIdx) {
        return ((double) stateCountGOR3[stateIdx][centralAAIdx] / calculateStateCountSumGOR3(centralAAIdx));
    }

    // Getter
    public int getNumAA() {
        return numAA;
    }

    public GORMethod getGORMethod() {
        return gorMethod;
    }

    public int getHalfWindow() {
        return halfWindow;
    }

    public int getNumStates() {
        return numStates;
    }

    public int getWindowSize() {
        return windowSize;
    }

    public int[] getStateCountGOR1() {
        return stateCountGOR1;
    }

    public int[][] getStateCountGOR3() {
        return stateCountGOR3;
    }

    public int[][][] getStateCountGOR4() {
        return stateCountGOR4;
    }

    public int[][][] getGor1ModelMatrix() {
        return gor1ModelMatrix;
    }

    public int[][][][] getGor3ModelMatrix() {
        return gor3ModelMatrix;
    }

    public void setGor3ModelMatrix(int[][][][] gor3ModelMatrix) {
        this.gor3ModelMatrix = gor3ModelMatrix;
    }

    public int[][][][][][] getGor4ModelMatrix() {
        return gor4ModelMatrix;
    }

    public void setGor4ModelMatrix(int[][][][][][] gor4ModelMatrix) {
        this.gor4ModelMatrix = gor4ModelMatrix;
    }

    public void setGor1ModelMatrix(int[][][] gor1ModelMatrix) {
        this.gor1ModelMatrix = gor1ModelMatrix;
    }

    static void main() {

    }
}

