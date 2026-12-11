package vali;

public class ValidationOutput {
    public ValidationOutput() {}

    public void print(ValidationResult result) {
        System.out.printf(">%s %.4f %.4f %.4f %.4f %.4f %.4f%n",
                result.getHeader(),
                result.getAlignmentScore(),
                result.getSensitivity(), result.getSpecificity(),
                result.getCoverage(), result.getMse(), result.getInverseMSE());
        System.out.println(result.getId1()+": "+result.getPredicted1());
        System.out.println(result.getId2()+": "+result.getPredicted2());
        System.out.println(result.getId1()+": "+result.getReference1());
        System.out.println(result.getId2()+": "+result.getReference2());
    }

    public void printHtml(ValidationResult result, int lineWidth) {
        String pred1 = result.getPredicted1();
        String pred2 = result.getPredicted2();
        String ref1  = result.getReference1();
        String ref2  = result.getReference2();
        String id1   = result.getId1();
        String id2   = result.getId2();

        StringBuilder sb = new StringBuilder();
        sb.append("<div class='val-block'>");

        // Header + Stats
        sb.append(String.format(
                "<div class='val-header'>%s</div>" +
                        "<span class='val-stats'>Score: %.4f | Sensitivity: %.4f | Specificity: %.4f | Coverage: %.4f | MSE: %.4f | Inv. MSE: %.4f</span>",
                result.getHeader(),
                result.getAlignmentScore(),
                result.getSensitivity(), result.getSpecificity(),
                result.getCoverage(), result.getMse(), result.getInverseMSE()
        ));

        sb.append("<pre class='val-ali'>");
        int len = Math.max(pred1.length(), Math.max(pred2.length(), Math.max(ref1.length(), ref2.length())));

        for (int offset = 0; offset < len; offset += lineWidth) {
            int end = Math.min(offset + lineWidth, len);
            int chunkLen = end - offset;
            int start = offset + 1;
            int padding = chunkLen - String.valueOf(start).length() - String.valueOf(end).length();

            // Positionszeile
            sb.append(String.format("<span class='pos'>%-15s%d%s%d</span>\n",
                    "Position:", start,
                    " ".repeat(Math.max(1, padding)),
                    end));

            // id1 predicted
            sb.append(String.format("%-15s", id1 + ":"));
            for (int i = offset; i < end && i < pred1.length(); i++) {
                char p1 = pred1.charAt(i);
                char p2 = i < pred2.length() ? pred2.charAt(i) : '-';
                char r1 = i < ref1.length()  ? ref1.charAt(i)  : '-';
                char r2 = i < ref2.length()  ? ref2.charAt(i)  : '-';
                sb.append(colorChar(p1, p2, r1, r2));
            }
            sb.append("\n");

            // id2 predicted
            sb.append(String.format("%-15s", id2 + ":"));
            for (int i = offset; i < end && i < pred2.length(); i++) {
                char p1 = i < pred1.length() ? pred1.charAt(i) : '-';
                char p2 = pred2.charAt(i);
                char r1 = i < ref1.length()  ? ref1.charAt(i)  : '-';
                char r2 = i < ref2.length()  ? ref2.charAt(i)  : '-';
                sb.append(colorChar(p2, p1, r2, r1));
            }
            sb.append("\n");

            // id1 reference
            sb.append(String.format("%-15s", id1 + " ref:"));
            for (int i = offset; i < end && i < ref1.length(); i++) {
                sb.append(ref1.charAt(i));
            }
            sb.append("\n");

            // id2 reference
            sb.append(String.format("%-15s", id2 + " ref:"));
            for (int i = offset; i < end && i < ref2.length(); i++) {
                sb.append(ref2.charAt(i));
            }
            sb.append("\n\n");
        }

        System.out.println(sb.toString());
    }

    private String colorChar(char c, char partner, char ref, char refPartner) {
        boolean predPaired = (c != '-' && partner != '-');
        boolean refPaired  = (ref != '-' && refPartner != '-');
        String cssClass;
        if (!predPaired && !refPaired) {
            cssClass = "val-correct";
        } else if (predPaired && refPaired) {
            if (c == ref && partner == refPartner) {
                cssClass = "val-correct";
            } else {
                cssClass = "val-shifted";
            }
        } else {
            cssClass = "val-wrong";
        }
        return String.format("<span class='%s'>%c</span>", cssClass, c);
    }
}
