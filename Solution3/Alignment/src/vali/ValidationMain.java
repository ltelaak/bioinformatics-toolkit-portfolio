package vali;
import ali.ParserAndRunner;
import picocli.CommandLine;
import picocli.CommandLine.Option;
import picocli.CommandLine.Command;

import java.io.File;
import java.util.List;
import java.util.Map;

@Command(name = "java -jar validateAli.jar", mixinStandardHelpOptions = true)
public class ValidationMain implements Runnable {
    @Option(names ="-f", required = true, paramLabel = "<alignment-pairs>", description = "file containing alignment pairs")
    File inputFile;
    @Option(names = "-html", description = "print results in html format")
    boolean html;
    @Option(names = "-width", description = "legnth of line for validation output")
    int lineWidth;

    public static void main(String[] args) {
        new CommandLine(new ValidationMain()).execute(args);
    }

    @Override
    public void run() {
        try{
            ValidationParser parser = new ValidationParser();
            AlignmentValidator validator = new AlignmentValidator();
            ValidationOutput outputter = new ValidationOutput();

            List<Map<String,String>> entries = parser.redValidate(inputFile);
            for(Map<String,String> entry : entries) {
                String id1 = entry.get("id1");
                String id2 = entry.get("id2");
                ValidationResult result = validator.validate(entry.get(id1+"_pred"), entry.get(id2+"_pred"), entry.get(id1+"_ref"), entry.get(id2+"_ref"));
                result.setId1(id1);
                result.setId2(id2);
                result.setAlignmentScore(Double.parseDouble(entry.get("score")));
                result.setHeader(entry.get("header"));
                if(html) {
                    outputter.printHtml(result, lineWidth);
                }
                else {
                    outputter.print(result);
                }
            }

        } catch (Exception e) {
            System.err.println(e.getMessage());
        }
    }
}
