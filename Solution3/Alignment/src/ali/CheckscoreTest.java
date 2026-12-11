package ali;

import java.io.File;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

public class CheckscoreTest {
    public static void main(String[] args) {

        FileParser parser = new FileParser();
        Checkscore checker = new Checkscore();
        File input_file = new File(args[0]);
        File matrix_file = new File(args[1]);



        try{
            List<Map<String, String>>  input = new ArrayList<Map<String, String>>();
            input = parser.readOutfile(input_file);
            SubstitutionMatrix matrix = new SubstitutionMatrix(matrix_file);

            String idA = "";
            String idB = "";
            String seqA = "";
            String seqB = "";
            double score= 0;
            double score_check = 0;
            int count = 0;




            for( Map map : input){
                idA = map.get("id1").toString();
                idB = map.get("id2").toString();
                seqA = map.get(idA).toString();
                seqB = map.get(idB).toString();
                score = Double.parseDouble(map.get("score").toString());

                if(seqA.length() != seqB.length()){
                    continue;
                }
                score_check = checker.score(seqA, seqB, matrix, -1, AlignmentMode.FREESHIFT);

                if(equalsWithTolerance(score, score_check)){count ++;}
                if(!equalsWithTolerance(score, score_check)){
                    System.out.println("Wrong score at : " + idA + "\n" + seqA + "\n" + idB + "\n" + seqB);
                    System.out.println("My Score : " + score_check);
                    System.out.println("Real Score : " + score);
                }

            }
            System.out.println("eigener count: " + count);
            System.out.println("alignment count: " + input.size());
        }
        catch(Exception e){
            e.printStackTrace();
        }



    }

    private static boolean equalsWithTolerance(double x, double y) {
        return Math.abs(x - y) <= 1e-9;
    }
}
