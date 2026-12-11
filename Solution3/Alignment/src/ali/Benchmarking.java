package ali;

import java.io.File;
import java.io.FileWriter;
import java.io.IOException;
import java.io.PrintWriter;
import java.util.Random;

public class Benchmarking {
    private static final String AAalphabet = "ACDEFGHIKLMNPQRSTVWY";
    private static final Random rand = new Random(42);


    public static void main(String[] args) throws IOException {
        SubstitutionMatrix subMatrix = new SubstitutionMatrix(new File(args[0]));
        NWAligner aligner = new NWAligner(subMatrix, -2);

        int[] lengths = {2, 4, 6, 8, 10, 12};
        int[] dpLengths = {2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 25, 30, 40, 64, 128, 256, 512};
        int pairs = 5000;
        int pairsrecursive = 200;

        long globalStart = System.nanoTime();
        long maxTotalMS = 20 * 60 * 1000L;

        PrintWriter pwRecursive = new PrintWriter(new FileWriter("Solution3/Alignment/src/output/benchmarc_rec.txt"));
        PrintWriter pwDP = new PrintWriter(new FileWriter("Solution3/Alignment/src/output/benchmarc_dp.txt"));
        int x= 0;

        for( int length : lengths ) {
            if ((System.nanoTime() - globalStart)/1000000 > maxTotalMS) {
                System.err.println("Zeitlimit überschrittten");
                break;
            }
            String[] s1 = new String[pairsrecursive];
            String[] s2 = new String[pairsrecursive];
            for (int i = 0; i < pairsrecursive; i++) {
                s1[i] = randomString(length);
                s2[i]= randomString(length);
            }
            long start = System.nanoTime();
            for (int i = 0; i < pairsrecursive; i++) {
                aligner.alignRecursive(s1[i], s2[i]);
            }
            long elapsed = System.nanoTime() - start;
            double timePerAli = (elapsed /1000.0)/pairsrecursive;
            pwRecursive.printf("%d\t%.3f%n", length, timePerAli);
            pwRecursive.flush();
            System.err.println(x);
            x++;
        }
        long dpStart = System.nanoTime();
        for (int length : dpLengths) {
            if ((System.nanoTime() - dpStart)/1000000 > maxTotalMS) {
                System.err.println("Zeitlimit überschrittten");
                break;
            }
            String[] s1 = new String[pairs];
            String[] s2 = new String[pairs];
            for (int i = 0; i < pairs; i++) {
                s1[i] = randomString(length);
                s2[i]= randomString(length);
            }
            long start = System.nanoTime();
            for (int i = 0; i < pairs; i++) {
                aligner.align("a",s1[i],"b", s2[i], AlignmentMode.GLOBAL, false);
            }
            long elapsed = System.nanoTime() - start;
            double timePerAli = (elapsed /1000.0)/pairs;
            pwDP.printf("%d\t%.3f%n", length, timePerAli);
            pwDP.flush();

        }
        pwRecursive.close();
        pwDP.close();
    }


    private static String randomString(int length) {
        StringBuilder str = new StringBuilder();
        for (int i = 0; i < length; i++) {
            str.append(AAalphabet.charAt(rand.nextInt(AAalphabet.length())));
        }
        return str.toString();
    }
}
