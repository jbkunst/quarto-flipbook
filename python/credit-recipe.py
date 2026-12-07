from sklearn.model_selection import train_test_split
from mlfeatures import Recipe, Selectors as s
from mlfeatures import StepDummy, StepImputeMedian, StepImputeMode, StepNormalize
from mlfeatures.data import credit

credit_train, credit_test = train_test_split(
    credit, train_size=0.75, stratify=credit["Status"], random_state=1
)
credit_train

(
    Recipe(data=credit_train, target="Status")
    .add(StepImputeMedian(s.numeric_features()))
    .add(StepImputeMode(s.nominal_features()))
    .add(StepDummy(s.nominal_features()))
    .add(StepNormalize(s.numeric_features()))
)
