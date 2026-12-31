export interface LinearPriceBin {
  bucket: string;
  minL: number;
  maxL: number;
  count: number;
  sharePct: number;
}

export interface LogPriceBin {
  bucket: string;
  count: number;
  sharePct: number;
}

export interface BrandVolumeItem {
  brand: string;
  count: number;
  sharePct: number;
  medianPriceL: number;
  automaticPct: number;
}

export interface FuelItem {
  fuel: string;
  count: number;
  sharePct: number;
  mean: number;
  median: number;
  q1: number;
  q3: number;
  min: number;
  max: number;
  medianKmDriven: number;
}

export interface TransmissionItem {
  transmission: string;
  count: number;
  sharePct: number;
  mean: number;
  median: number;
  q1: number;
  q3: number;
  min: number;
  max: number;
  medianAge: number;
  medianPowerBhp: number;
}

export interface AgeCohortItem {
  cohort: string;
  count: number;
  sharePct: number;
  mean: number;
  median: number;
  changePct: number;
}

export interface AgeTrendItem {
  age: number;
  manualMedian: number | null;
  manualCount: number;
  automaticMedian: number | null;
  automaticCount: number;
}

export interface ScatterSamplePoint {
  name: string;
  brand: string;
  age: number;
  year: number;
  priceL: number;
  km: number;
  mileageKmpl: number | null;
  fuel: string;
  transmission: string;
  anomaly: boolean;
}

export interface MileageBinItem {
  bucket: string;
  count: number;
  medianPriceL: number | null;
  meanPriceL: number | null;
}

export interface BrandPriceRankedItem {
  brand: string;
  count: number;
  mean: number;
  median: number;
  q1: number;
  q3: number;
}

export interface MissingAuditRow {
  column: string;
  rawMissing: number;
  rawPct: number;
  dedupMissing: number;
  dedupPct: number;
  issues: string;
  action: string;
}

export interface CleaningLogRow {
  step: string;
  impact: string;
  rationale: string;
}

export interface FlaggedAnomalyRow {
  category: string;
  vehicleName: string;
  year: number;
  observedValue: string;
  assessment: string;
}

export interface NumericalStatRow {
  feature: string;
  column: string;
  count: number;
  mean: number;
  median: number;
  std: number;
  min: number;
  q1: number;
  q3: number;
  iqr: number;
  max: number;
  skewness: number;
}

export interface CategoricalStatRow {
  category: string;
  count: number;
  sharePct: number;
  medianPriceL: number;
  meanPriceL: number;
}

export interface OutlierSummaryRow {
  feature: string;
  q1: number;
  q3: number;
  iqr: number;
  lowerFence: number;
  upperFence: number;
  lowOutliers: number;
  highOutliers: number;
  totalPct: number;
}

export interface InsightItem {
  id: number;
  title: string;
  accent: string;
  body: string;
}

export interface CarRecord {
  id: number;
  name: string;
  brand: string;
  year: number;
  age: number;
  price: number;
  priceL: number;
  km: number;
  fuel: string;
  sellerType: string;
  transmission: string;
  owner: string;
  mileage: number | null;
  mileageUnit: string | null;
  engineCc: number | null;
  powerBhp: number | null;
  seats: number | null;
  kmAnomaly: boolean;
}

export interface AutoScopeSummary {
  meta: {
    projectTitle: string;
    shortTitle: string;
    subtitle: string;
    studentName: string;
    batchLabel: string;
    category: string;
    datasetName: string;
    originalSource: string;
    kaggleUrl: string;
    mirrorUrl: string;
    license: string;
    currencyNote: string;
    accessDateUtc: string;
    reportDate: string;
    referenceYear: number;
    minBrandSample: number;
    githubUrl: string;
    liveUrl: string;
    pdfPath: string;
  };
  overview: {
    rawRows: number;
    rawCols: number;
    cleanRows: number;
    cleanCols: number;
    uniqueBrands: number;
    topBrand: string;
    topBrandSharePct: number;
    top4SharePct: number;
    duplicatesRemoved: number;
    duplicatesPct: number;
    missingSpecRowsRetained: number;
    meanPriceInr: number;
    medianPriceInr: number;
    minPriceInr: number;
    maxPriceInr: number;
    meanPriceL: number;
    medianPriceL: number;
    minPriceL: number;
    maxPriceL: number;
    p95PriceL: number;
    under10LPct: number;
    over30LCount: number;
    yearMin: number;
    yearMax: number;
  };
  cleaning: {
    dupExclPrice: number;
    rowsMissingRaw: number;
    rowsMissingDedup: number;
    rowsMissingCleanCore: number;
    mileageUnitsRaw: Record<string, number>;
    invalidMileageZero: number;
    invalidPowerZero: number;
    invalidPowerBlank: number;
    missingAudit: MissingAuditRow[];
    cleaningLog: CleaningLogRow[];
    flaggedAnomalies: FlaggedAnomalyRow[];
  };
  descriptiveStats: {
    numerical: NumericalStatRow[];
    mileageKmkg: {
      count: number;
      mean: number;
      median: number;
      min: number;
      max: number;
      cng_count: number;
      lpg_count: number;
    };
    categorical: {
      fuel: CategoricalStatRow[];
      transmission: CategoricalStatRow[];
      owner: CategoricalStatRow[];
      sellerType: CategoricalStatRow[];
    };
    outlierSummary: OutlierSummaryRow[];
  };
  charts: {
    priceDistribution: {
      linearBins: LinearPriceBin[];
      logBins: LogPriceBin[];
      omittedLuxuryCount: number;
      observation: string;
    };
    brandVolume: {
      items: BrandVolumeItem[];
      observation: string;
    };
    fuelDistribution: {
      items: FuelItem[];
      observation: string;
    };
    transmissionDistribution: {
      items: TransmissionItem[];
      observation: string;
    };
    ageVsPrice: {
      cohorts: AgeCohortItem[];
      trendByAge: AgeTrendItem[];
      scatterSample: ScatterSamplePoint[];
      pearsonR: number;
      spearmanRho: number;
      observation: string;
    };
    usageAndMileageVsPrice: {
      kmPearsonR: number;
      kmSpearmanRho: number;
      kmObservation: string;
      mileagePearsonR: number;
      mileageSpearmanRho: number;
      mileageBins: MileageBinItem[];
      mileageObservation: string;
    };
    brandPriceRanked: {
      items: BrandPriceRankedItem[];
      observation: string;
    };
    correlationMatrix: {
      labels: string[];
      pearson: number[][];
      spearman: number[][];
      nKmpl: number;
      observation: string;
    };
  };
  insights: InsightItem[];
  explorerMeta: {
    totalRecords: number;
    brands: string[];
    fuels: string[];
    transmissions: string[];
    owners: string[];
    sellerTypes: string[];
  };
}
