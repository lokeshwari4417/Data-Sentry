export interface User {
  id: string;
  email: string;
  full_name?: string;
  role: string;
  is_active: boolean;
  created_at: string;
}

export interface DocumentItem {
  id: string;
  user_id?: string;
  original_filename: string;
  file_type: string;
  file_size: number;
  status: 'uploaded' | 'analyzing' | 'analyzed' | 'redacting' | 'redacted' | 'error';
  created_at: string;
  updated_at: string;
  risk_score?: number;
  risk_level?: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  total_entities?: number;
}

export interface DetectedEntity {
  id: string;
  entity_type: string;
  category: 'Personal' | 'Financial' | 'Confidential' | 'Other';
  text?: string;
  masked_value: string;
  start_char: number;
  end_char: number;
  page_number: number;
  bounding_box?: {
    x0: number;
    y0: number;
    x1: number;
    y1: number;
  };
  confidence: number;
  severity: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  detection_method: string;
  explanation: string;
  is_custom: boolean;
}

export interface DocumentAnalysis {
  id: string;
  document_id: string;
  risk_score: number;
  risk_level: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  total_entities: number;
  processing_time_ms: number;
  category_breakdown: Record<string, number>;
  risk_breakdown: {
    raw_weighted_sum?: number;
    diversity_factor?: number;
    categories_found?: string[];
    severities_count?: Record<string, number>;
    critical_credentials_present?: boolean;
    explanation?: string;
  };
  page_count: number;
  page_texts?: Record<string, string>;
  entities: DetectedEntity[];
  created_at: string;
}

export interface RedactionJob {
  id: string;
  document_id: string;
  output_filename: string;
  redaction_style: 'SOLID_BLACK' | 'CUSTOM_COLOR' | 'TEXT_REDACTED' | 'CATEGORY_LABEL';
  status: string;
  entity_count: number;
  download_url: string;
  created_at: string;
}

export interface VerificationCheck {
  check_name: string;
  passed: boolean;
  description: string;
}

export interface VerificationResult {
  id: string;
  redaction_job_id: string;
  document_id: string;
  passed: boolean;
  remaining_leaks_count: number;
  checks_performed: VerificationCheck[];
  details: Record<string, any>;
  verified_at: string;
}

export interface DashboardOverview {
  total_documents: number;
  total_entities_detected: number;
  documents_protected: number;
  high_risk_documents: number;
  average_risk_score: number;
  recent_activity: Array<{
    id: string;
    action: string;
    status: string;
    timestamp: string;
    document_id?: string;
    details?: Record<string, any>;
  }>;
  risk_distribution: Record<string, number>;
  category_distribution: Record<string, number>;
  storage?: {
    total_size_mb: number;
    total_files: number;
    breakdown?: {
      originals: { count: number; size_bytes: number };
      redacted: { count: number; size_bytes: number };
      reports: { count: number; size_bytes: number };
      temporary: { count: number; size_bytes: number };
      logs: { count: number; size_bytes: number };
      database: { count: number; size_bytes: number };
    };
  };
}

export interface AuditLog {
  id: string;
  action: string;
  status: string;
  ip_address?: string;
  details?: Record<string, any>;
  timestamp: string;
}

export interface UserSettings {
  theme?: string;
  default_redaction_style?: string;
  custom_mask_color?: string;
  data_retention_days?: number;
  auto_verify?: boolean;
  auto_verify_after_redaction?: boolean;
  mask_logs?: boolean;
}

export interface StorageItem {
  id: string;
  filename: string;
  stored_filename: string;
  file_type: string;
  file_size: number;
  file_size_formatted: string;
  upload_date: string;
  sha256: string;
  category: 'GENUINE' | 'DUPLICATE' | 'DUMMY_SAMPLE' | 'TEMPORARY' | 'ORPHANED';
  reason: string;
  is_safe_to_delete: boolean;
  is_original: boolean;
  is_duplicate: boolean;
  duplicate_of_id?: string | null;
  duplicate_of_name?: string | null;
  duplicates_count: number;
}

export interface StorageScanResponse {
  total_documents: number;
  genuine_documents: number;
  dummy_documents: number;
  duplicate_documents: number;
  temporary_files: number;
  orphaned_files: number;
  total_storage_bytes: number;
  total_storage_mb: number;
  total_storage_formatted: string;
  recoverable_bytes: number;
  recoverable_mb: number;
  recoverable_formatted: string;
  items: StorageItem[];
}

export interface RemovedItemDetail {
  id: string;
  filename: string;
  category: string;
  bytes_recovered: number;
}

export interface CleanupResponse {
  success: boolean;
  message: string;
  files_scanned: number;
  duplicates_removed: number;
  dummy_removed: number;
  temp_removed: number;
  orphaned_removed: number;
  total_removed: number;
  storage_recovered_bytes: number;
  storage_recovered_mb: number;
  storage_recovered_formatted: string;
  remaining_documents: number;
  remaining_storage_mb: number;
  remaining_storage_formatted: string;
  removed_items: RemovedItemDetail[];
}
