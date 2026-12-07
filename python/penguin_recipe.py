from palmerpenguins import load_penguins
import polars as pl
from mlfeatures import Recipe, Selectors as s
from mlfeatures import StepImputeMean, StepUnknown, StepDummy, StepNormalize, StepPca

raw = load_penguins().drop(columns="year")
penguins = pl.DataFrame(raw.astype(object).where(raw.notna(), None).to_dict("list"))
sample = penguins[[2, 3, 4, 6]]
recipe = Recipe(data=penguins, target="species")
sample

recipe = recipe.add(StepImputeMean(s.numeric_features()))
recipe.fit(penguins).transform(sample)

recipe = recipe.add(StepUnknown(s.nominal_features()))
recipe.fit(penguins).transform(sample)

recipe = recipe.add(StepDummy(s.nominal_features()))
recipe.fit(penguins).transform(sample)

recipe = recipe.add(StepNormalize(s.numeric_features()))
recipe.fit(penguins).transform(sample)

recipe = recipe.add(StepPca(s.numeric_features(), num_comp=2))
recipe.fit(penguins).transform(sample)
