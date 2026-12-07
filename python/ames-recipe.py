from mlfeatures import Recipe, Selectors as s
from mlfeatures import StepDummy, StepNormalize
from mlfeatures.data import ames_mini

ames = ames_mini.select("Street", "Sale_Price")
houses = ames.group_by("Street", maintain_order=True).head(2)
houses

recipe = Recipe(data=ames, target="Sale_Price")
encoded = recipe.add(StepDummy(s.col("Street")))
encoded.fit(ames).transform(houses)

scaled = encoded.add(StepNormalize(s.numeric_features()))
scaled.fit(ames).transform(houses)
