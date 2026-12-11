package common.FileIO;

import common.TrainedModel;
import common.Enums.AminoAcid;
import common.Enums.GORMethod;
import common.Enums.SecStructure;

import java.io.IOException;
import java.io.PrintWriter;
import java.io.FileWriter;

public class ModelWriter {
    public static void write(TrainedModel model, String path) throws IOException {
        if (model.getGORMethod() == GORMethod.GOR1) {
            try (PrintWriter pw = new PrintWriter(new FileWriter(path))) {
                pw.println("// Matrix3D");
                SecStructure[] order = {SecStructure.Coil, SecStructure.Sheet, SecStructure.Helix};
                for (SecStructure state : order) {
                    pw.println();
                    pw.println("=" + state.toChar() + "=");
                    pw.println();
                    for (AminoAcid aa : AminoAcid.values()) {
                        StringBuilder sb = new StringBuilder();
                        sb.append(aa.toChar());
                        for (int i = 0; i < 2 * model.getHalfWindow() + 1; i++) {
                            sb.append("\t").append(model.getGor1ModelMatrix()[state.ordinal()][aa.ordinal()][i]);
                        }
                        pw.println(sb);
                    }
                }
            }
        } else if (model.getGORMethod() == GORMethod.GOR3) {
            try (PrintWriter pw = new PrintWriter(new FileWriter(path))) {
                pw.println("// Matrix4D");
                SecStructure[] order = {SecStructure.Coil, SecStructure.Sheet, SecStructure.Helix};
                for (AminoAcid CenterAA : AminoAcid.values()) {
                    for (SecStructure state : order) {
                        pw.println();
                        pw.println("=" + CenterAA.toChar() + "," + state.toChar() + "=");
                        pw.println();
                        for (AminoAcid winowAA : AminoAcid.values()) {
                            StringBuilder sb = new StringBuilder();
                            sb.append(winowAA.toChar());
                            for (int i = 0; i < 2 * model.getHalfWindow() + 1; i++) {

                                sb.append("\t").append(model.getGor3ModelMatrix()[state.ordinal()][CenterAA.ordinal()][winowAA.ordinal()][i]);
                            }
                            pw.println(sb);
                        }
                    }
                }
            }
        } else if (model.getGORMethod() == GORMethod.GOR4) {
            try (PrintWriter pw = new PrintWriter(new FileWriter(path))) {
                pw.println("// Matrix6D");
                SecStructure[] order = {SecStructure.Coil, SecStructure.Sheet, SecStructure.Helix};
                for (SecStructure state : order) {
                    for (AminoAcid AAcenter : AminoAcid.values()) {
                        for (AminoAcid AAlinks : AminoAcid.values()) {
                            for (int k2 = -model.getHalfWindow(); k2 <= model.getHalfWindow(); k2++) {
                                pw.println();
                                pw.println("=" + state.toChar() + "," + AAcenter.toChar() + "," + AAlinks.toChar() + "," +
                                        k2 + "=");
                                pw.println();
                                for (AminoAcid AArechts : AminoAcid.values()) {
                                    StringBuilder sb = new StringBuilder();
                                    sb.append(AArechts.toChar());
                                    for (int k1 = 0; k1 < 2 * model.getHalfWindow() + 1; k1++) {

                                        sb.append("\t").append(model.getGor4ModelMatrix()[state.ordinal()][AAcenter.ordinal()][AAlinks.ordinal()][k2 +
                                                model.getHalfWindow()][AArechts.ordinal()][k1]);
                                    }
                                    pw.println(sb);
                                }
                            }
                        }
                    }
                }
                pw.println();
                pw.println("// Matrix4D");
                for (AminoAcid CenterAA : AminoAcid.values()) {
                    for (SecStructure state2 : order) {
                        pw.println();
                        pw.println("=" + CenterAA.toChar() + "," + state2.toChar() + "=");
                        pw.println();
                        for (AminoAcid winowAA : AminoAcid.values()) {
                            StringBuilder sb = new StringBuilder();
                            sb.append(winowAA.toChar());
                            for (int i = 0; i < 2 * model.getHalfWindow() + 1; i++) {

                                sb.append("\t").append(model.getGor3ModelMatrix()[state2.ordinal()][CenterAA.ordinal()][winowAA.ordinal()][i]);
                            }
                            pw.println(sb);
                        }
                    }
                }
            }
        }
    }
}
