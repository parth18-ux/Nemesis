from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Fluid(BaseModel):
    model_config = ConfigDict(extra='forbid', allow_inf_nan=False)
    D_mm: float = Field(gt=0, le=20, description='Drop diameter, mm')
    V: float = Field(gt=0, le=20, description='Impact speed, m/s')
    rho: float = Field(gt=0, le=5000, description='Density, kg/m3')
    mu: float = Field(gt=0, le=10, description='Viscosity, Pa s')
    sigma: float = Field(gt=0, le=1, description='Surface tension, N/m')

class PredictIn(Fluid):
    surface: str = 'D200'
    phi: Optional[float] = Field(None, ge=0, le=1, description='Plateau fraction, custom surfaces only')
    phi_sd: float = Field(0, ge=0, le=1)
    depth_um: Optional[float] = Field(None, ge=0, le=1000, description='Channel depth, custom surfaces only')
    theta_adv: Optional[float] = Field(None, gt=0, le=180, description='Advancing contact angle, deg (information only)')

    @model_validator(mode='after')
    def _custom(self):
        if self.surface == 'custom' and (self.phi is None or self.depth_um is None): raise ValueError('custom surface needs phi and depth_um')
        if self.surface != 'custom' and (self.phi is not None or self.depth_um is not None): raise ValueError('use surface="custom" to give phi and depth_um')
        return self

class WettabilityIn(Fluid):
    theta_adv: float = Field(gt=0, le=180, description='Advancing contact angle of water on the substrate, deg')

class CFDIn(Fluid):
    theta: float = Field(gt=30, le=180, description='Static contact angle, deg')
    level: int = Field(8, ge=7, le=9, description='Max grid refinement level (8 used in Results 4; 6 and below proved unreliable, Week 3)')
    t_end: float = Field(4, gt=0, le=10, description='End time in units of D/V')
    theta_rec: Optional[float] = Field(None, gt=0, le=180, description='Receding angle, deg (default: same as theta)')
    ln_ratio: Optional[float] = Field(None, ge=0, le=20,
                                      description='Cox-Voinov ln(L/l); 0 = static angle; default: from the grid and a 1 nm slip length below 130 deg, static above')

    @model_validator(mode='after')
    def _rec(self):
        if self.theta_rec is not None and self.theta_rec > self.theta: raise ValueError('theta_rec must not exceed theta')
        return self

V21_MODELS = ('baseline', 'matern52', 'structured', 'physics_residual', 'sem_gp')
ModelName = Literal['baseline', 'matern52', 'structured', 'physics_residual', 'sem_gp', 'unified_laan']

class CurveIn(PredictIn):
    V_min: float = Field(0.484, gt=0, le=20); V_max: float = Field(1.711, gt=0, le=20); n: int = Field(30, ge=2, le=200)
    model: ModelName = Field('unified_laan', description='v2.1 models take named surfaces only')

    @model_validator(mode='after')
    def _range(self):
        if self.V_min >= self.V_max: raise ValueError('V_min must be below V_max')
        if self.model != 'unified_laan' and self.surface == 'custom': raise ValueError('custom surfaces on the curve need model unified_laan')
        return self

Objective = Literal['max', 'min', 'target']

class CompareIn(Fluid):
    surfaces: Optional[list[str]] = Field(None, max_length=50, description='Default: all known surfaces')
    objective: Objective = 'max'
    target: float = Field(0, ge=0, le=10)

class FluidProps(BaseModel):
    model_config = ConfigDict(extra='forbid', allow_inf_nan=False)
    rho: float = Field(gt=0, le=5000); mu: float = Field(gt=0, le=10); sigma: float = Field(gt=0, le=1)

class DesignIn(BaseModel):
    model_config = ConfigDict(extra='forbid', allow_inf_nan=False)
    fluids: list[FluidProps] = Field(min_length=1, max_length=10)
    V: float = Field(gt=0, le=20); D_mm: float = Field(gt=0, le=20)
    objective: Objective = 'min'; target: float = Field(0, ge=0, le=10); robust: bool = True

class InverseIn(FluidProps):
    D_mm: float = Field(gt=0, le=20)
    target: float = Field(gt=1, le=10, description='Wanted beta_max')
    include_refh: bool = Field(False, description='Also search the smooth plate, whose interval undercovers')

class RecommendIn(BaseModel):
    model_config = ConfigDict(extra='forbid', allow_inf_nan=False)
    n: int = Field(5, ge=1, le=10)
    cost: dict[Literal['D', 'S'], float] = Field(default_factory=dict, description='Relative fabrication cost per depth family')

    @model_validator(mode='after')
    def _pos(self):
        if any(v <= 0 for v in self.cost.values()): raise ValueError('cost must be positive')
        return self

class ImpactIn(Fluid):
    """v2.1 request fields; spacing/depth/phi/texvol for surface="custom" (v2.1), phi/depth_um/phi_sd/theta_adv for unified_laan."""
    surface: str = 'D200'
    model: ModelName = 'baseline'
    spacing: Optional[float] = Field(None, gt=0, le=1e4); depth: Optional[float] = Field(None, ge=0, le=1e3)
    phi: Optional[float] = Field(None, ge=0, le=1); texvol: Optional[float] = Field(None, ge=0, le=1e3)
    phi_sd: Optional[float] = Field(None, ge=0, le=1); depth_um: Optional[float] = Field(None, ge=0, le=1000); theta_adv: Optional[float] = Field(None, gt=0, le=180)

class ModelsIn(ImpactIn):
    model: ModelName = 'baseline'
    models: list[ModelName] = Field(default_factory=lambda: [*V21_MODELS, 'unified_laan'], min_length=1, max_length=6)

class Interval(BaseModel):
    lower: float; upper: float; q: float; method: str

class Reliability(BaseModel):
    status: Literal['within_validated_domain', 'outside_validated_domain']
    reasons: list[str]; sd_percentile: Optional[float] = None

class PredictOut(BaseModel):
    beta_max: float; interval90: Interval; physics: dict[str, float]; descriptors: dict; reliability: Reliability; model: dict[str, str]
