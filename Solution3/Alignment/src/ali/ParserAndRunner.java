package ali;

import picocli.CommandLine;
import picocli.CommandLine.Option;
import picocli.CommandLine.Command;

import java.io.File;
import java.util.List;
import java.util.Map;

@Command(name = "java -jar alignment.jar", mixinStandardHelpOptions = true)
public class ParserAndRunner implements Runnable {
    @Option(names = "--go", defaultValue = "-12", paramLabel = "<gapopen>", description = "gap open penalty (default -12)")
    int gapOpen;
    @Option(names = "--ge", defaultValue = "-1", paramLabel = "<gapextend>", description = "gap extend penalty (default -1)")
    int gapExtend;
    @Option(names = "--dpmatrices", paramLabel = "<directory>", description = "output dynamix programming matrices")
    String dpMatricesDirectory;
    @Option(names = "--check", description = "calculate checkscores for all alignments and output only incorrect alignments")
    boolean checkscore;
    @Option(names = "--pairs", paramLabel = "<pairfile>", description = "path to pairs file")
    File pairsFile;
    @Option(names = "--seqlib", paramLabel = "<seqlibfile>", description = "path to sequence library file")
    File seqlibFile;
    @Option(names = "-m", required = true, paramLabel = "<matrixname>", description = "path to substitution matrix file")
    File substitutionMatrixFile;
    @Option(names = "--mode", paramLabel = "<local|global|freeshift>", description = "alignment mode")
    String alignmentMode;
    @Option(names = "--format", paramLabel = "<scores|ali|html>", description = "output format:%n\tscores: scores only%n\tali: scores + alignment in plaintext%n\thtml: scores + alignment in html")
    String format;
    @Option(names = "--nw", description = "use NW/SW algorithms instead of Gotoh")
    boolean nw;
    @Option(names = "--validation", description = "run with reference alignment and get output in format for validateAli input")
    boolean validation;
    @Option(names = "--input", paramLabel = "<inputfile>", description = "inputfile wiht references used with --validation")
    File inputFile;
    @Option(names = "--fixedpoints", paramLabel = "<i1,j1:i2,j2:...>", description = "fixed points for alignment e.g. 10,15:25,30")
    String fixedPointsStr;
    @Option(names = "--fpheatmap", description = "output fixed point score heatmap")
    boolean fpHeatmap;
    @Option(names = "--heatmap", paramLabel = "<directory>", description = "output fixed point heatmap to directory")
    String heatmapDir;
    @Option(names = "--width", description="line length for alignment sequence output")
    int width;

    public static void main(String[] args) {
        new CommandLine(new ParserAndRunner()).execute(args);
    }

    public void run() {
        try {
            FileParser fileParser = new FileParser();
            List<Map<String, String>> data;
            SubstitutionMatrix subMatrix = new SubstitutionMatrix(substitutionMatrixFile);
            Checkscore checker = new Checkscore();
            OutputFormatter formatter = new OutputFormatter();

            if (validation) {
                data = fileParser.readReferences(inputFile);
            } else {
                data = fileParser.readBoth(pairsFile, seqlibFile);
            }

            boolean wantMatrices = false;
            if (dpMatricesDirectory != null) {
                wantMatrices = true;
            } else {
                wantMatrices = false;
            }
            boolean wantAlignment = false;
            if (validation) {
                wantAlignment = true;
            } else {
                switch (format) {
                    case "ali", "html":
                        wantAlignment = true;
                        break;
                    case "scores":
                        wantAlignment = false;
                        break;
                }
            }
            AlignmentMode mode = AlignmentMode.GLOBAL;
            if (validation) {
                mode = AlignmentMode.GLOBAL;
            } else {
                switch (alignmentMode) {
                    case "local":
                        mode = AlignmentMode.LOCAL;
                        break;
                    case "global":
                        mode = AlignmentMode.GLOBAL;
                        break;
                    case "freeshift":
                        mode = AlignmentMode.FREESHIFT;
                        break;
                }
            }

            for (Map<String, String> pair : data) {
                String id1 = pair.get("id1");
                String id2 = pair.get("id2");
                String seq1 = validation ? pair.get(id1).trim() : pair.get("seq1");
                String seq2 = validation ? pair.get(id2).trim() : pair.get("seq2");

                AlignmentResult result;
                if (nw) {
                    NWAligner aligner = new NWAligner(subMatrix, gapExtend);

                    if (fpHeatmap || heatmapDir != null) {
                        String dir = heatmapDir != null ? heatmapDir : "output";
                        double[][] scores = aligner.computeFixedPointScores(seq1, seq2);
                        result = aligner.align(id1, seq1, id2, seq2, mode, true);
                        String pngPath = dir + File.separator + "heatmap_" + id1 + "_" + id2 + ".png";
                        formatter.printFixedPointHeatmapPng(scores, pngPath, result.getTracebackPath());
                    } else if (fixedPointsStr != null) {
                        List<int[]> fps = fileParser.parseFixedPoints(fixedPointsStr);
                        result = aligner.alignFixedPoint(id1, seq1, id2, seq2, mode, fps);
                    } else {
                        result = aligner.align(id1, seq1, id2, seq2, mode, wantMatrices);
                    }

                } else {
                    GotohAligner aligner = new GotohAligner(subMatrix, gapOpen, gapExtend);

                    if (fpHeatmap || heatmapDir != null) {
                        String dir = heatmapDir != null ? heatmapDir : "output";
                        double[][] scores = aligner.computeFixedPointScores(seq1, seq2);
                        result = aligner.gotohAlign(id1, seq1, id2, seq2, mode);
                        String pngPath = dir + File.separator + "heatmap_" + id1 + "_" + id2 + ".png";
                        formatter.printFixedPointHeatmapPng(scores, pngPath, result.getTracebackPath());
                    } else if (fixedPointsStr != null) {
                        List<int[]> fps = fileParser.parseFixedPoints(fixedPointsStr);
                        result = aligner.fixedPointAlign(id1, seq1, id2, seq2, fps, mode);
                    } else {
                        result = aligner.gotohAlign(id1, seq1, id2, seq2, mode);
                    }

                }
                if (validation) {
                    String ref1 = pair.get(id1 + "_ref".trim());
                    String ref2 = pair.get(id2 + "_ref".trim());
                    formatter.printValidation(result, ref1, ref2);
                } else {
                    if (!checkscore) {
                        formatter.print(result, format, dpMatricesDirectory, width);
                    }
                }
            }
        } catch (Exception e) {
            System.err.println(e.getMessage());
            System.exit(1);
        }

    }

    private boolean equalsWithTolerance(double x, double y) {
        return Math.abs(x - y) <= 1e-9;
    }
}
