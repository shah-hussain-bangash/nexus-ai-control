# Frozen runtime-dialog forced-colour surface regression

Baseline389e63a. Original four keyboard/motion checks passed but screenshots showed dark-theme page text bleeding through the dialog. Add an explicit opaque-surface assertion,freeze before baseline,retain all four outcomes and use exact test bytes for the permanent regression. No old evidence relabeling,primary upgrade,merge or deployment.
