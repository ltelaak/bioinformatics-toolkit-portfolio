package train;

import common.SequenceData.ProteinRecord;
import common.TrainedModel;

import java.util.List;

public interface Trainer {
    TrainedModel train(List<ProteinRecord> records, int halfWindow);
}
