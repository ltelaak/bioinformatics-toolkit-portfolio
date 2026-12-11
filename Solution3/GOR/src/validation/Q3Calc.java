package validation;

public class Q3Calc {
    public static int [] compute(String observed, String predicted) {
        int [] counts = new int[6];//corrH,corrE,corrC, totalH,totalE,totalC
        for (int i=0;i<predicted.length();i++) {//predicted nie länger
            if (predicted.charAt(i)=='-') {
                continue;
            }
            else {
                int stateIdx = stateIndex(observed.charAt(i));
                if (stateIdx == -1) {//überspring unbekanntes
                    continue;
                }
                counts[3 + stateIdx]++;  //3+ da total counts am ende sein sollen (3+H=3)

                if (observed.charAt(i)==predicted.charAt(i)) {
                    counts[stateIdx]++;
                }

            }

            }
        return counts; //returned gesammelte daten


        }

    public static int stateIndex(char s){
        if (s=='H') {
            return 0;
        }
        else if (s=='E') {
            return 1;
        }
        else if (s=='C') {
            return 2;
        }
        else return -1;

    }

}
