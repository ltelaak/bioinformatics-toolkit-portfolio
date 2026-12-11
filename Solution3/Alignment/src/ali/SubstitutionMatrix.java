package ali;

import java.io.*;

public class SubstitutionMatrix {
    private double[][] matrix;
    private String aaAlphabet;

    public SubstitutionMatrix(File file) throws IOException {
        int row = 0;
        try (BufferedReader br = new BufferedReader(new FileReader(file))) {
            String line;
            while ((line = br.readLine()) != null) {
                line = line.trim();
                if (line.startsWith("#") || line.isEmpty()) {
                    continue;
                }
                if (line.startsWith("ROWINDEX")) {
                    String[] alphabetLine = line.split("ROWINDEX");
                    aaAlphabet = alphabetLine[1].trim();
                    int size = aaAlphabet.length();
                    matrix = new double[size][];
                    for (int i = 0; i < size; i++) {
                        matrix[i] = new double[i + 1];
                    }
                } else if (line.startsWith("MATRIX")) {
                    String[] matrixLine = line.trim().split("\\s+");
                    for (int col = 0; col <= row; col++) {
                        matrix[row][col] = Double.parseDouble(matrixLine[col + 1]);
                    }
                    row++;
                }
            }
        }
        if (matrix == null) {
            throw new InvalidObjectException("Matrix not in the right format");
        }
    }

    public double getSubScore(char a, char b) {
        int i = aaAlphabet.indexOf(Character.toUpperCase(a));
        int j = aaAlphabet.indexOf(Character.toUpperCase(b));

        if (i < j) {
            return matrix[j][i];
        }
        return matrix[i][j];
    }
}