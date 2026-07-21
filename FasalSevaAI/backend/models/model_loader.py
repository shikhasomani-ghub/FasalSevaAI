import os
import inspect
import joblib
from config.settings import MODELS_PATH

def patch_xgb(model):
    """Patch XGBoost model to handle version mismatches"""
    try:
        from xgboost import XGBModel
        if isinstance(model, XGBModel):
            for cls in (XGBModel, model.__class__):
                sig = inspect.signature(cls.__init__)
                for p in sig.parameters.keys():
                    if not hasattr(model, p):
                        setattr(model, p, None)
            if hasattr(model, "get_booster"):
                model.get_booster().feature_names = None
    except Exception:
        pass

# Load ML Models
spoilage_regressor = joblib.load(os.path.join(MODELS_PATH, 'spoilage_regressor.pkl'))
patch_xgb(spoilage_regressor)

spoilage_classifier = joblib.load(os.path.join(MODELS_PATH, 'spoilage_classifier.pkl'))
patch_xgb(spoilage_classifier)

price_model = joblib.load(os.path.join(MODELS_PATH, 'price_model_v2.pkl'))
patch_xgb(price_model)

le_crop_v2 = joblib.load(os.path.join(MODELS_PATH, 'le_crop_v2.pkl'))
le_state_v2 = joblib.load(os.path.join(MODELS_PATH, 'le_state_v2.pkl'))
