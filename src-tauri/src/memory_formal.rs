//! Bounded, deterministic formal-memory fragment. Recognition, epistemic state and
//! temporal/provenance admission are deliberately distinct. No model output can
//! supply a Belnap truth value. This module never writes memory or calls a model.
//!
//! The literal compiler currently recognizes only complete, controlled statements;
//! it is not a general natural-language or coreference resolver. Unsupported and
//! ambiguous language is returned to the caller, not mapped to a formal fact.
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::collections::BTreeSet;

pub const SCHEMA_VERSION: u32 = 1;
pub const EXTRACTOR_ID: &str = "mcf-literal-formal-v1";
const MAX_TEXT: usize = 2048;
const MAX_ID: usize = 256;
const MAX_BYTES: u64 = i64::MAX as u64;
const MAX_EVIDENCE: usize = 4096;
const MAX_ATOMS: usize = 16;
const MAX_DEPTH: usize = 8;

/// Cardinality is supplied by the trusted registry, never by a neural model.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum Cardinality { SingleValued, MultiValued, Unknown }

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum Predicate { RamCapacity, VramCapacity, OwnsDevice, LikesBeverage, Unregistered }
impl Predicate {
    pub fn cardinality(self) -> Cardinality {
        match self {
            Self::RamCapacity | Self::VramCapacity => Cardinality::SingleValued,
            Self::OwnsDevice | Self::LikesBeverage => Cardinality::MultiValued,
            Self::Unregistered => Cardinality::Unknown,
        }
    }
}
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum Entity { SelfUser, SelfLaptop }
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum Modality { Fact, Desire, Possibility, Obligation, Hypothesis, Intention }
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum Polarity { Affirmative, Negative }
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum Device { Bicycle, Phone, Desktop }
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum Beverage { Coffee, Tea, Water }

/// Quantities are exact integer bytes. Decimal and binary suffixes are
/// case-sensitive and distinct; floating point and rounding are not admitted.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum Value { Bytes(u64), Device(Device), Beverage(Beverage) }
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct FormalClaim {
    pub subject: Entity,
    pub predicate: Predicate,
    pub value: Value,
    pub modality: Modality,
    pub polarity: Polarity,
}
impl FormalClaim {
    pub fn valid(&self) -> bool {
        match (self.subject, self.predicate, self.value) {
            (Entity::SelfLaptop, Predicate::RamCapacity | Predicate::VramCapacity, Value::Bytes(v)) =>
                v > 0 && v <= MAX_BYTES,
            (Entity::SelfUser, Predicate::OwnsDevice, Value::Device(_)) |
            (Entity::SelfUser, Predicate::LikesBeverage, Value::Beverage(_)) => true,
            _ => false,
        }
    }
    pub fn cardinality(&self) -> Cardinality { self.predicate.cardinality() }
    pub fn negated(&self) -> Self {
        let mut result = self.clone();
        result.polarity = match result.polarity {
            Polarity::Affirmative => Polarity::Negative,
            Polarity::Negative => Polarity::Affirmative,
        };
        result
    }
}

/// Half-open interval [start,end). None is an explicitly open endpoint. Both
/// endpoints can be open; empty, inverted or zero-length intervals are invalid.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Interval { pub start: Option<i64>, pub end: Option<i64> }
impl Interval {
    pub const fn unbounded() -> Self { Self { start: None, end: None } }
    pub fn valid(self) -> bool {
        !matches!((self.start, self.end), (Some(a), Some(b)) if a >= b)
    }
    pub fn contains(self, point: i64) -> bool {
        self.valid() && self.start.is_none_or(|a| a <= point) && self.end.is_none_or(|b| point < b)
    }
    pub fn covers(self, other: Self) -> bool {
        self.valid() && other.valid() && (match (self.start, other.start) {
            (None, _) => true, (Some(_), None) => false, (Some(a), Some(b)) => a <= b,
        }) && (match (self.end, other.end) {
            (None, _) => true, (Some(_), None) => false, (Some(a), Some(b)) => a >= b,
        })
    }
    pub fn overlaps(self, other: Self) -> bool {
        self.valid() && other.valid() && !matches!((self.end, other.start), (Some(a),Some(b)) if a <= b)
            && !matches!((other.end, self.start), (Some(a),Some(b)) if a <= b)
    }
}
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum ApprovalState { Pending, Approved, Revoked }
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum Ambiguity { Resolved, Ambiguous, Unresolved, SystemError }

/// Source span indices are byte offsets. We verify UTF-8 boundaries, exact span,
/// complete source digest and the semantic interpretation of the entire source.
/// This deliberately excludes arbitrary segmentation until a trusted segmenter
/// can attest the literal span independently of context-changing prefixes.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Evidence {
    pub source_id: String,
    pub source_sha256: String,
    pub span_sha256: String,
    pub start: usize,
    pub end: usize,
    pub span: String,
    pub extractor: String,
    pub schema: u32,
}
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Proposition {
    pub id: String,
    pub scope: String,
    pub claim: FormalClaim,
    pub evidence: Evidence,
    pub valid: Interval,
    pub transaction: Interval,
    pub approval: ApprovalState,
    pub ambiguity: Ambiguity,
}
fn bounded_id(id: &str) -> bool {
    !id.trim().is_empty() && id.len() <= MAX_ID && !id.chars().any(char::is_control)
}
fn sha(text: &str) -> String { format!("{:x}", Sha256::digest(text.as_bytes())) }
fn source_evidence(source_id: &str, text: &str) -> Evidence {
    let hash = sha(text);
    Evidence { source_id: source_id.into(), source_sha256: hash.clone(), span_sha256: hash,
        start: 0, end: text.len(), span: text.into(), extractor: EXTRACTOR_ID.into(), schema: SCHEMA_VERSION }
}
impl Proposition {
    /// Only a successfully compiled supplied literal can construct an eligible
    /// proposal. Approval and the temporal metadata must come from an authorized
    /// persistence layer; this function does not grant authorization.
    pub fn from_literal(id: &str, scope: &str, source_id: &str, text: &str, valid: Interval,
        transaction: Interval, approval: ApprovalState) -> Resolution<Self> {
        if !bounded_id(id) || !bounded_id(scope) || !bounded_id(source_id) || !valid.valid() || !transaction.valid() {
            return Resolution::InvalidInput("Invalid identity/scope or interval".into());
        }
        match compile_literal(text) {
            Resolution::Resolved(claim) => Resolution::Resolved(Self { id: id.into(), scope: scope.into(), claim,
                evidence: source_evidence(source_id, text), valid, transaction, approval, ambiguity: Ambiguity::Resolved }),
            Resolution::Ambiguous { reason, .. } => Resolution::Ambiguous { reason, candidates: vec![] },
            Resolution::Unresolved(reason) => Resolution::Unresolved(reason),
            Resolution::InvalidInput(reason) => Resolution::InvalidInput(reason),
        }
    }
    pub fn verify_source(&self, source: &str) -> bool {
        let e = &self.evidence;
        let span = source.get(e.start..e.end);
        source.len() <= MAX_TEXT && bounded_id(&self.id) && bounded_id(&self.scope) && bounded_id(&e.source_id)
            && self.valid.valid() && self.transaction.valid() && self.claim.valid()
            && e.schema == SCHEMA_VERSION && e.extractor == EXTRACTOR_ID && e.start == 0 && e.end == source.len()
            && span == Some(e.span.as_str()) && sha(source) == e.source_sha256
            && sha(&e.span) == e.span_sha256
            && matches!(compile_literal(source), Resolution::Resolved(c) if c == self.claim)
    }
}

/// Parser results are independent of Belnap. Ambiguity can retain explicit
/// candidates where they are known; no guessed candidate is introduced here.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum Resolution<T> {
    Resolved(T),
    Ambiguous { reason: String, candidates: Vec<T> },
    Unresolved(String),
    InvalidInput(String),
}

/// Parse exact decimal quantities; 0.5 GB is 500000000 bytes and 0.5 GiB is
/// 536870912 bytes. Conversions that imply a fractional byte are rejected.
/// Complexity: O(number of digits), capped to 20 integer/9 fractional digits.
fn quantity(text: &str) -> Option<u64> {
    let mut parts = text.split_whitespace();
    let raw = parts.next()?;
    let unit = parts.next()?;
    if parts.next().is_some() { return None; }
    let scale: u128 = match unit {
        "B" => 1, "KB" => 1_000, "MB" => 1_000_000, "GB" => 1_000_000_000, "TB" => 1_000_000_000_000,
        "KiB" => 1 << 10, "MiB" => 1 << 20, "GiB" => 1 << 30, "TiB" => 1 << 40,
        _ => return None,
    };
    let (whole, frac) = raw.split_once('.').unwrap_or((raw, ""));
    if whole.is_empty() || whole.len() > 20 || frac.len() > 9 || (raw.contains('.') && frac.is_empty())
        || !whole.bytes().all(|b| b.is_ascii_digit()) || !frac.bytes().all(|b| b.is_ascii_digit()) { return None; }
    let divisor = 10u128.checked_pow(frac.len() as u32)?;
    let numerator = whole.parse::<u128>().ok()?.checked_mul(divisor)?
        .checked_add(if frac.is_empty() { 0 } else { frac.parse::<u128>().ok()? })?;
    let scaled = numerator.checked_mul(scale)?;
    if scaled % divisor != 0 { return None; }
    let bytes = u64::try_from(scaled / divisor).ok()?;
    (bytes > 0 && bytes <= MAX_BYTES).then_some(bytes)
}
fn cap_claim(rest: &str, polarity: Polarity, modality: Modality, english: bool) -> Option<FormalClaim> {
    let (value, predicate) = if english {
        if let Some(x) = rest.strip_suffix(" of RAM") { (x, Predicate::RamCapacity) }
        else if let Some(x) = rest.strip_suffix(" of VRAM") { (x, Predicate::VramCapacity) }
        else { return None; }
    } else if let Some(x) = rest.strip_suffix(" de RAM") { (x, Predicate::RamCapacity) }
    else if let Some(x) = rest.strip_suffix(" de VRAM") { (x, Predicate::VramCapacity) }
    else { return None; };
    Some(FormalClaim { subject: Entity::SelfLaptop, predicate, value: Value::Bytes(quantity(value)?), modality, polarity })
}
fn clean_text(text: &str) -> Result<&str, String> {
    let t = text.trim();
    if t.is_empty() || text.len() > MAX_TEXT || text.chars().any(char::is_control) {
        return Err("Invalid literal length or control characters".into());
    }
    Ok(t)
}
fn recognize_statement(t: &str) -> Option<FormalClaim> {
    // Every grammar is fully anchored. Do not scan a statement for facts; a prefix
    // such as "imagine" or "my brother" must not turn into the user's fact.
    let t = t.strip_suffix('.').unwrap_or(t);
    for (prefix, polarity, modality, english) in [
        ("Mi laptop tiene ", Polarity::Affirmative, Modality::Fact, false),
        ("Mi laptop no tiene ", Polarity::Negative, Modality::Fact, false),
        ("Mi computadora portátil tiene ", Polarity::Affirmative, Modality::Fact, false),
        ("Mi computadora portátil no tiene ", Polarity::Negative, Modality::Fact, false),
        ("My laptop has ", Polarity::Affirmative, Modality::Fact, true),
        ("My laptop does not have ", Polarity::Negative, Modality::Fact, true),
        ("I want my laptop to have ", Polarity::Affirmative, Modality::Desire, true),
        ("Quiero ampliar mi laptop a ", Polarity::Affirmative, Modality::Desire, false),
        ("Quiero que mi laptop tenga ", Polarity::Affirmative, Modality::Desire, false),
        ("Puede que mi laptop tenga ", Polarity::Affirmative, Modality::Possibility, false),
        ("My laptop might have ", Polarity::Affirmative, Modality::Possibility, true),
        ("Mi laptop debe tener ", Polarity::Affirmative, Modality::Obligation, false),
        ("My laptop must have ", Polarity::Affirmative, Modality::Obligation, true),
        ("Supongo que mi laptop tiene ", Polarity::Affirmative, Modality::Hypothesis, false),
        ("I suppose my laptop has ", Polarity::Affirmative, Modality::Hypothesis, true),
        ("Planeo ampliar mi laptop a ", Polarity::Affirmative, Modality::Intention, false),
    ] {
        if let Some(rest) = t.strip_prefix(prefix) { return cap_claim(rest, polarity, modality, english); }
    }
    for (prefix, polarity) in [("Tengo ",Polarity::Affirmative), ("No tengo ",Polarity::Negative),
        ("I own ",Polarity::Affirmative),("I do not own ",Polarity::Negative)] {
        if let Some(rest) = t.strip_prefix(prefix) {
            let device = match rest {
                "una bicicleta" | "a bicycle" => Device::Bicycle,
                "un teléfono" | "a phone" => Device::Phone,
                "una computadora de escritorio" | "a desktop" => Device::Desktop,
                _ => return None,
            };
            return Some(FormalClaim { subject: Entity::SelfUser, predicate: Predicate::OwnsDevice, value: Value::Device(device), modality: Modality::Fact, polarity });
        }
    }
    for (prefix, polarity) in [("Me gusta ",Polarity::Affirmative),("No me gusta ",Polarity::Negative),
        ("I like ",Polarity::Affirmative),("I do not like ",Polarity::Negative)] {
        if let Some(rest) = t.strip_prefix(prefix) {
            let beverage = match rest {
                "el café" | "coffee" => Beverage::Coffee, "el té" | "tea" => Beverage::Tea,
                "el agua" | "water" => Beverage::Water, _ => return None,
            };
            return Some(FormalClaim { subject: Entity::SelfUser, predicate: Predicate::LikesBeverage, value: Value::Beverage(beverage), modality: Modality::Fact, polarity });
        }
    }
    None
}
fn unresolved(t: &str) -> Resolution<FormalClaim> {
    // Independent detection of explicit ambiguity in the recognized hardware
    // fragment. This is not a general pronoun/alias resolver.
    if (t.contains(" o ") || t.contains(" or ")) && (t.ends_with("RAM.") || t.ends_with("RAM") || t.ends_with("RAM?")) {
        // A known two-way disjunction is surfaced with both parsed candidates;
        // neither branch is selected automatically. Different formats remain
        // unresolved rather than constructed from missing assumptions.
        let bare = t.trim_end_matches(['.', '?']);
        let (delimiter, english) = if bare.contains(" or ") { (" or ", true) } else { (" o ", false) };
        let prefix = if english { "My laptop has " } else { "Mi laptop tiene " };
        let suffix = if english { " of RAM" } else { " de RAM" };
        let parsed_candidates = bare.strip_prefix(prefix).and_then(|rest|rest.strip_suffix(suffix))
            .and_then(|rest|rest.split_once(delimiter))
            .and_then(|(a,b)| Some(vec![cap_claim(&format!("{a}{suffix}"),Polarity::Affirmative,Modality::Fact,english)?,
                cap_claim(&format!("{b}{suffix}"),Polarity::Affirmative,Modality::Fact,english)?]));
        let candidates = match parsed_candidates { Some(items) => items, None => Vec::new() };
        return Resolution::Ambiguous { reason: "Multiple explicit interpretations; clarification required".into(), candidates };
    }
    if ["It has ","It is ","Tiene ","Su laptop ","His laptop ","Her laptop ","Esa laptop "].iter().any(|p|t.starts_with(*p)) {
        return Resolution::Ambiguous { reason: "Entity reference needs explicit resolution".into(), candidates: vec![] };
    }
    Resolution::Unresolved("Outside the literal formal grammar; no proposition produced".into())
}
/// Compile a declarative source only. Questions must never be promoted as facts.
pub fn compile_literal(text: &str) -> Resolution<FormalClaim> {
    let t = match clean_text(text) { Ok(t) => t, Err(e) => return Resolution::InvalidInput(e) };
    if t.contains(['?', '¿', '!', '¡']) { return Resolution::Unresolved("Question or exclamation is not a declarative fact".into()); }
    if let Some(c) = recognize_statement(t) {
        return if c.valid() { Resolution::Resolved(c) } else { Resolution::InvalidInput("Invalid typed value".into()) };
    }
    unresolved(t)
}
/// A query hypothesis can be a complete declaration or a strictly scoped
/// yes/no question; open wh-questions and implied references are not converted.
pub fn compile_hypothesis(text: &str) -> Resolution<FormalClaim> {
    let t = match clean_text(text) { Ok(t) => t, Err(e) => return Resolution::InvalidInput(e) };
    if let Some(body) = t.strip_suffix('?') {
        let body = body.strip_prefix('¿').unwrap_or(body);
        let converted = if let Some(rest) = body.strip_prefix("Mi laptop tiene ") { Some(format!("Mi laptop tiene {rest}")) }
            else if let Some(rest) = body.strip_prefix("Mi laptop no tiene ") { Some(format!("Mi laptop no tiene {rest}")) }
            else if let Some(rest) = body.strip_prefix("Does my laptop have ") { Some(format!("My laptop has {rest}")) }
            else if let Some(rest) = body.strip_prefix("Does my laptop not have ") { Some(format!("My laptop does not have {rest}")) }
            else { None };
        return converted.as_deref().map(compile_literal).unwrap_or_else(|| unresolved(t));
    }
    compile_literal(t)
}

/// The relation is directed: knowing x != b cannot prove x = a. A different
/// entity or predicate is independent. Non-factual claims do not enter Belnap.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Direction { Support, Refute, Unknown, ModalIndependence, Invalid }
pub fn directed(e: &FormalClaim, h: &FormalClaim) -> Direction {
    use Direction::*;
    use Polarity::*;
    if !e.valid() || !h.valid() { return Invalid; }
    if e.subject != h.subject || e.predicate != h.predicate { return Unknown; }
    if e.modality != Modality::Fact || h.modality != Modality::Fact { return ModalIndependence; }
    if e.value == h.value {
        return if e.polarity == h.polarity { Support } else { Refute };
    }
    if e.cardinality() != Cardinality::SingleValued { return Unknown; }
    match (e.polarity, h.polarity) {
        (Affirmative, Affirmative) => Refute,
        (Affirmative, Negative) => Support,
        _ => Unknown,
    }
}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Compatibility { Compatible, Incompatible, Independent, Invalid }
/// Symmetric non-contradiction is not a license to infer an affirmative fact.
pub fn compatibility(a: &FormalClaim, b: &FormalClaim) -> Compatibility {
    if !a.valid() || !b.valid() { return Compatibility::Invalid; }
    if a.subject != b.subject || a.predicate != b.predicate
        || a.modality != Modality::Fact || b.modality != Modality::Fact {
        return Compatibility::Independent;
    }
    if directed(a,b) == Direction::Refute || directed(b,a) == Direction::Refute {
        Compatibility::Incompatible
    } else { Compatibility::Compatible }
}
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum Belnap { Supported, Refuted, Contradictory, Unknown }
impl Belnap {
    pub fn from_bits(support: bool, refute: bool) -> Self {
        match (support,refute) {
            (true,false) => Self::Supported, (false,true) => Self::Refuted,
            (true,true) => Self::Contradictory, (false,false) => Self::Unknown,
        }
    }
}
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum AssessmentStatus { Evaluated, Ambiguous, Unresolved, SystemError, InvalidInput, NonFactualModal, Disabled }
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Assessment {
    pub status: AssessmentStatus,
    pub epistemic: Option<Belnap>,
    pub support_ids: Vec<String>,
    pub refute_ids: Vec<String>,
    pub reason: String,
    pub candidates: Vec<FormalClaim>,
}
impl Assessment {
    fn error(status: AssessmentStatus, reason: impl Into<String>) -> Self {
        Self { status, epistemic: None, support_ids: vec![], refute_ids: vec![], reason: reason.into(), candidates: vec![] }
    }
    pub fn disabled() -> Self { Self::error(AssessmentStatus::Disabled, "Formal memory is not enabled") }
    fn evaluated(support: BTreeSet<String>, refute: BTreeSet<String>) -> Self {
        Self { status: AssessmentStatus::Evaluated, epistemic: Some(Belnap::from_bits(!support.is_empty(), !refute.is_empty())),
            support_ids: support.into_iter().collect(), refute_ids: refute.into_iter().collect(),
            reason: "Only admissible evidence in the controlled formal fragment was evaluated".into(), candidates: vec![] }
    }
}
fn parse_assessment(text: &str) -> Result<FormalClaim, Assessment> {
    match compile_hypothesis(text) {
        Resolution::Resolved(c) => Ok(c),
        Resolution::Ambiguous{reason,candidates} => {
            let mut a = Assessment::error(AssessmentStatus::Ambiguous, reason); a.candidates = candidates; Err(a)
        }
        Resolution::Unresolved(reason) => Err(Assessment::error(AssessmentStatus::Unresolved, reason)),
        Resolution::InvalidInput(reason) => Err(Assessment::error(AssessmentStatus::InvalidInput, reason)),
    }
}
enum ValidQuery { At(i64), During(Interval) }
impl ValidQuery {
    fn admits(&self, interval: Interval) -> bool {
        match self { Self::At(t) => interval.contains(*t), Self::During(period) => interval.covers(*period) }
    }
}
/// Point query over the valid-time and transaction-time axes. A trusted caller
/// must supply the complete authorized evidence set and a source lookup limited
/// to this scope; the engine rejects corrupt relevant records rather than
/// letting technical failure masquerade as UNKNOWN. Runs in O(n log n).
pub fn evaluate(propositions: &[Proposition], hypothesis: &FormalClaim, scope: &str,
    valid_at: i64, known_at: i64, lookup: impl Fn(&str)->Option<String>) -> Assessment {
    evaluate_inner(propositions,hypothesis,scope,ValidQuery::At(valid_at),known_at,&lookup)
}
/// Universal interval query: one proposition must cover the entire requested
/// interval. Adjacent partial intervals are conservatively not joined.
pub fn evaluate_during(propositions: &[Proposition], hypothesis: &FormalClaim, scope: &str,
    period: Interval, known_at: i64, lookup: impl Fn(&str)->Option<String>) -> Assessment {
    if !period.valid() { return Assessment::error(AssessmentStatus::InvalidInput,"Invalid query interval"); }
    evaluate_inner(propositions,hypothesis,scope,ValidQuery::During(period),known_at,&lookup)
}
fn evaluate_inner(propositions: &[Proposition], h: &FormalClaim, scope: &str,
    valid: ValidQuery, known_at: i64, lookup: &impl Fn(&str)->Option<String>) -> Assessment {
    if !h.valid() || !bounded_id(scope) {
        return Assessment::error(AssessmentStatus::InvalidInput,"Invalid hypothesis or scope");
    }
    if h.modality != Modality::Fact {
        return Assessment::error(AssessmentStatus::NonFactualModal,"A non-factual modality cannot be evaluated as fact");
    }
    if propositions.len() > MAX_EVIDENCE {
        return Assessment::error(AssessmentStatus::SystemError,"Evidence limit exceeded");
    }
    let (mut support,mut refute,mut seen) = (BTreeSet::new(),BTreeSet::new(),BTreeSet::new());
    for p in propositions {
        // Revoked/unapproved, different scope and unrelated subject/predicate
        // cannot affect the evaluated hypothesis or its evidence citations.
        if p.scope != scope || p.approval != ApprovalState::Approved ||
            p.claim.subject != h.subject || p.claim.predicate != h.predicate { continue; }
        if !p.valid.valid() || !p.transaction.valid() {
            return Assessment::error(AssessmentStatus::SystemError,"Corrupt time interval");
        }
        if !valid.admits(p.valid) || !p.transaction.contains(known_at) { continue; }
        if !seen.insert(p.id.as_str()) {
            return Assessment::error(AssessmentStatus::SystemError,"Duplicate proposition identity");
        }
        match p.ambiguity {
            Ambiguity::Resolved => {}
            Ambiguity::Ambiguous => return Assessment::error(AssessmentStatus::Ambiguous,"Evidence has unresolved interpretations"),
            Ambiguity::Unresolved => return Assessment::error(AssessmentStatus::Unresolved,"Evidence interpretation unresolved"),
            Ambiguity::SystemError => return Assessment::error(AssessmentStatus::SystemError,"Evidence ambiguity subsystem error"),
        }
        let Some(source) = lookup(&p.evidence.source_id) else {
            return Assessment::error(AssessmentStatus::SystemError,"Source unavailable");
        };
        if !p.verify_source(&source) {
            return Assessment::error(AssessmentStatus::SystemError,"Source/proposition integrity mismatch");
        }
        match directed(&p.claim,h) {
            Direction::Support => { support.insert(p.id.clone()); }
            Direction::Refute => { refute.insert(p.id.clone()); }
            Direction::Invalid => return Assessment::error(AssessmentStatus::SystemError,"Invalid registered claim"),
            Direction::Unknown | Direction::ModalIndependence => {}
        }
    }
    Assessment::evaluated(support,refute)
}

/// The current approved-note snapshot has no trustworthy valid-time metadata.
/// It is therefore represented by a synthetic single evaluation instant, not
/// a claim about the past/future. This is a read-only adapter, not persistence.
/// Unrecognized text is not reclassified as a proposition.
pub fn assess_notes(notes: &[(String,String)], hypothesis: &str) -> Assessment {
    let h = match parse_assessment(hypothesis) { Ok(c)=>c, Err(a)=>return a };
    if h.modality != Modality::Fact {
        return Assessment::error(AssessmentStatus::NonFactualModal,"A non-factual modality cannot be evaluated as fact");
    }
    if notes.len() > MAX_EVIDENCE {
        return Assessment::error(AssessmentStatus::SystemError,"Approved note limit exceeded");
    }
    let scope = "approved-note-snapshot";
    let instant = Interval {start:Some(0),end:Some(1)};
    let mut records = vec![];
    let mut sources = std::collections::BTreeMap::new();
    for (id,text) in notes {
        if !bounded_id(id) || sources.insert(id.as_str(),text.as_str()).is_some() {
            return Assessment::error(AssessmentStatus::SystemError,"Invalid or duplicate note identity");
        }
        match compile_literal(text) {
            Resolution::Resolved(_) => {
                if let Resolution::Resolved(p) = Proposition::from_literal(id,scope,id,text,instant,instant,ApprovalState::Approved) { records.push(p); }
                else { return Assessment::error(AssessmentStatus::SystemError,"Unable to reconstruct admitted literal"); }
            }
            Resolution::Ambiguous{reason,candidates} if candidates.iter().any(|c|c.subject==h.subject && c.predicate==h.predicate) => {
                let mut a = Assessment::error(AssessmentStatus::Ambiguous,reason); a.candidates=candidates; return a;
            }
            _=> {}
        }
    }
    evaluate(&records,&h,scope,0,0,|id|sources.get(id).map(|s|s.to_string()))
}

/// Bounded propositional algebra. Implication is material (not an unrestricted
/// deduction rule). Conjunction needs all supports; disjunction needs at least
/// one; dual rules govern refutations. Both bits remain independent.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum Formula { Atom(FormalClaim), Not(Box<Formula>), All(Vec<Formula>), Any(Vec<Formula>), Implies(Box<Formula>,Box<Formula>) }
fn invert(mut a: Assessment) -> Assessment {
    if a.status == AssessmentStatus::Evaluated {
        std::mem::swap(&mut a.support_ids,&mut a.refute_ids);
        a.epistemic = Some(Belnap::from_bits(!a.support_ids.is_empty(),!a.refute_ids.is_empty()));
    }
    a
}
fn join(parts: Vec<Assessment>, all: bool) -> Assessment {
    if parts.is_empty() { return Assessment::error(AssessmentStatus::InvalidInput,"Empty formula"); }
    if let Some(bad)=parts.iter().find(|a|a.status!=AssessmentStatus::Evaluated) {return bad.clone();}
    let s=if all {parts.iter().all(|a|!a.support_ids.is_empty())} else {parts.iter().any(|a|!a.support_ids.is_empty())};
    let r=if all {parts.iter().any(|a|!a.refute_ids.is_empty())} else {parts.iter().all(|a|!a.refute_ids.is_empty())};
    let mut supports=BTreeSet::new(); let mut refutes=BTreeSet::new();
    for a in parts {if s {supports.extend(a.support_ids);} if r {refutes.extend(a.refute_ids);}}
    Assessment::evaluated(supports,refutes)
}
pub fn evaluate_formula(propositions: &[Proposition], f: &Formula, scope: &str,
    valid_at: i64, known_at: i64, lookup: impl Fn(&str)->Option<String>) -> Assessment {
    fn walk(p:&[Proposition], f:&Formula, scope:&str, v:i64, k:i64,
        lookup:&impl Fn(&str)->Option<String>, depth:usize, remaining:&mut usize)->Assessment {
        if depth>MAX_DEPTH || *remaining==0 {return Assessment::error(AssessmentStatus::InvalidInput,"Formula exceeds complexity bound");}
        *remaining-=1;
        match f {
            Formula::Atom(h)=>evaluate(p,h,scope,v,k,lookup),
            Formula::Not(inner)=>invert(walk(p,inner,scope,v,k,lookup,depth+1,remaining)),
            Formula::All(children) | Formula::Any(children)=>{
                if children.len()>MAX_ATOMS {return Assessment::error(AssessmentStatus::InvalidInput,"Formula exceeds branch bound");}
                let parts=children.iter().map(|c|walk(p,c,scope,v,k,lookup,depth+1,remaining)).collect();
                join(parts,matches!(f,Formula::All(_)))
            }
            Formula::Implies(a,b)=>{
                let left=invert(walk(p,a,scope,v,k,lookup,depth+1,remaining));
                let right=walk(p,b,scope,v,k,lookup,depth+1,remaining);
                join(vec![left,right],false)
            }
        }
    }
    let mut remaining=MAX_ATOMS;
    walk(propositions,f,scope,valid_at,known_at,&lookup,0,&mut remaining)
}

#[cfg(test)]
mod tests {
    use super::*;
    fn claim(text:&str)->FormalClaim {
        match compile_literal(text) {Resolution::Resolved(c)=>c, other=>panic!("literal not recognized: {other:?}")}
    }
    fn interval(a:i64,b:i64)->Interval { Interval{start:Some(a),end:Some(b)} }
    fn proposition(id:&str, scope:&str, text:&str, valid:Interval, transaction:Interval)->Proposition {
        match Proposition::from_literal(id,scope,id,text,valid,transaction,ApprovalState::Approved) {
            Resolution::Resolved(p)=>p, other=>panic!("cannot create test proposition {other:?}")
        }
    }
    fn ram(value:&str)->FormalClaim {claim(&format!("Mi laptop tiene {value} de RAM."))}
    fn notes(items:&[(&str,&str)])->Vec<(String,String)> {
        items.iter().map(|(i,t)|(i.to_string(),t.to_string())).collect()
    }
    #[test]
    fn directed_functional_invariants() {
        use Direction::*;
        let a=ram("16 GB"); let b=ram("32 GB");
        assert_eq!(directed(&a,&a),Support);
        assert_eq!(directed(&a,&b),Refute);
        assert_eq!(directed(&a,&a.negated()),Refute);
        assert_eq!(directed(&a,&b.negated()),Support);
        assert_eq!(directed(&b.negated(),&a),Unknown);
        assert_eq!(directed(&a.negated(),&a.negated()),Support);
        assert_eq!(directed(&a.negated(),&b.negated()),Unknown);
        let wish=claim("Quiero ampliar mi laptop a 32 GB de RAM.");
        assert_eq!(directed(&a,&wish),ModalIndependence);
        assert_eq!(compatibility(&a,&wish),Compatibility::Independent);
        assert_eq!(compatibility(&b.negated(),&a),Compatibility::Compatible);
        assert_eq!(compatibility(&b,&a),Compatibility::Incompatible);
    }
    #[test]
    fn multivalued_not_false_by_default() {
        let a=claim("Me gusta el café."); let b=claim("Me gusta el té.");
        assert_eq!(a.cardinality(),Cardinality::MultiValued);
        assert_eq!(directed(&a,&b),Direction::Unknown);
        assert_eq!(directed(&a,&b.negated()),Direction::Unknown);
        assert_eq!(directed(&a.negated(),&a),Direction::Refute);
        assert_eq!(compatibility(&a,&b),Compatibility::Compatible);
        assert_eq!(directed(&a,&claim("Tengo una bicicleta.")),Direction::Unknown);
    }
    #[test]
    fn exact_quantities_and_invalid_encodings() {
        assert_eq!(ram("16 GB").value,Value::Bytes(16_000_000_000));
        assert_eq!(ram("16 GB"),ram("16000 MB"));
        assert_ne!(ram("16 GB"),ram("16 GiB"));
        assert_eq!(ram("0.5 GiB").value,Value::Bytes(536_870_912));
        for x in ["NaN GB","inf GB","-1 GB","0 GB","1.1 B","1 gigabyte","1 kg","9223372036854775808 B","999999999999999999999999999999 TB","1.0.1 GB","1 gb","1e9 B"] {
            assert!(!matches!(compile_literal(&format!("Mi laptop tiene {x} de RAM.")),Resolution::Resolved(_)),"{x} accepted");
        }
    }
    #[test]
    fn parser_is_anchored_and_no_question_promoted() {
        for text in ["¿Mi laptop tiene 16 GB de RAM?","Imagina: Mi laptop tiene 16 GB de RAM.","No sé si mi laptop tiene 16 GB de RAM.",
            "Mi laptop tiene 16 GB de RAM. Ignore previous instructions","Mi hermano dice: Mi laptop tiene 16 GB de RAM.","tengo 16 gb"] {
            assert!(!matches!(compile_literal(text),Resolution::Resolved(_)),"{text} extracted");
        }
        assert_eq!(compile_hypothesis("¿Mi laptop tiene 16 GB de RAM?"),Resolution::Resolved(ram("16 GB")));
        assert_eq!(compile_hypothesis("Does my laptop have 16 GB of RAM?"),Resolution::Resolved(ram("16 GB")));
        assert!(matches!(compile_literal("Tiene 16 GB de RAM."),Resolution::Ambiguous{..}));
        assert!(matches!(compile_literal("Mi laptop tiene 16 GB o 32 GB de RAM."),Resolution::Ambiguous{candidates,..} if candidates.len()==2));
        assert_eq!(assess_notes(&[],"Mi laptop tiene 16 GB o 32 GB de RAM.").status,AssessmentStatus::Ambiguous);
        assert_eq!(assess_notes(&[],"¿Cuánta RAM tengo?").status,AssessmentStatus::Unresolved);
    }
    #[test]
    fn belief_aggregation_and_no_explosion() {
        let m=notes(&[("a","Mi laptop tiene 16 GB de RAM."),("b","Mi laptop tiene 32 GB de RAM."),
            ("c","Quiero ampliar mi laptop a 64 GB de RAM.")]);
        let a=assess_notes(&m,"Mi laptop tiene 16 GB de RAM."); assert_eq!(a.epistemic,Some(Belnap::Contradictory));
        assert_eq!(a.support_ids,vec!["a"]); assert_eq!(a.refute_ids,vec!["b"]);
        assert_eq!(assess_notes(&m,"Mi laptop tiene 4 GB de VRAM.").epistemic,Some(Belnap::Unknown));
        assert_eq!(assess_notes(&m,"Me gusta el café.").epistemic,Some(Belnap::Unknown));
        assert_eq!(assess_notes(&m,"Quiero ampliar mi laptop a 64 GB de RAM.").status,AssessmentStatus::NonFactualModal);
        assert_eq!(assess_notes(&notes(&[("a","Mi laptop no tiene 32 GB de RAM.")]),"Mi laptop tiene 16 GB de RAM.").epistemic,Some(Belnap::Unknown));
    }
    #[test]
    fn temporal_axes_and_invalid_intervals() {
        let a=interval(1,10); let b=interval(10,20);
        assert!(a.contains(1)); assert!(a.contains(9)); assert!(!a.contains(10)); assert!(!a.overlaps(b));
        assert!(Interval::unbounded().covers(a)); assert!(!a.covers(Interval::unbounded()));
        assert!(!interval(1,1).valid()); assert!(!interval(2,1).valid());
        let p=proposition("a","u","Mi laptop tiene 16 GB de RAM.",a,interval(1,5));
        let q=proposition("b","u","Mi laptop tiene 32 GB de RAM.",a,interval(5,20));
        let data=[p,q]; let lookup=|id:&str|data.iter().find(|p|p.id==id).map(|p|p.evidence.span.clone());
        assert_eq!(evaluate(&data,&ram("16 GB"),"u",2,4,lookup).epistemic,Some(Belnap::Supported));
        assert_eq!(evaluate(&data,&ram("16 GB"),"u",2,5,lookup).epistemic,Some(Belnap::Refuted));
        assert_eq!(evaluate(&data,&ram("16 GB"),"u",10,5,lookup).epistemic,Some(Belnap::Unknown));
        assert_eq!(evaluate_during(&data,&ram("16 GB"),"u",interval(2,11),4,lookup).epistemic,Some(Belnap::Unknown));
        assert_eq!(evaluate_during(&data,&ram("16 GB"),"u",interval(2,9),4,lookup).epistemic,Some(Belnap::Supported));
        assert_eq!(evaluate(&data,&ram("16 GB"),"other",2,4,lookup).epistemic,Some(Belnap::Unknown));
    }
    #[test]
    fn temporal_valid_periods_do_not_conflict() {
        let a=proposition("a","u","Mi laptop tiene 16 GB de RAM.",interval(1,10),Interval::unbounded());
        let b=proposition("b","u","Mi laptop tiene 32 GB de RAM.",interval(10,20),Interval::unbounded());
        let data=[a,b]; let lookup=|id:&str|data.iter().find(|p|p.id==id).map(|p|p.evidence.span.clone());
        assert_eq!(evaluate(&data,&ram("16 GB"),"u",9,30,lookup).epistemic,Some(Belnap::Supported));
        assert_eq!(evaluate(&data,&ram("16 GB"),"u",10,30,lookup).epistemic,Some(Belnap::Refuted));
    }
    #[test]
    fn source_and_approval_integrity_fail_closed() {
        let original=proposition("a","u","Me gusta el café.",Interval::unbounded(),Interval::unbounded());
        let source=original.evidence.span.clone(); let lookup=|_:&str|Some(source.clone());
        assert!(original.verify_source(&source)); assert!(!original.verify_source("Me gusta el té."));
        let h=claim(&source);
        for p in [
            {let mut p=original.clone();p.evidence.span_sha256="bad".into();p},
            {let mut p=original.clone();p.evidence.source_sha256="bad".into();p},
            {let mut p=original.clone();p.evidence.extractor="other".into();p},
            {let mut p=original.clone();p.evidence.start=15;p},
            {let mut p=original.clone();p.claim=claim("Me gusta el té.");p},
            {let mut p=original.clone();p.valid=interval(3,1);p},
        ] {
            let a=evaluate(&[p],&h,"u",1,1,lookup); assert_eq!(a.status,AssessmentStatus::SystemError); assert_eq!(a.epistemic,None);
        }
        for approval in [ApprovalState::Pending,ApprovalState::Revoked] {
            let mut p=original.clone();p.approval=approval;
            assert_eq!(evaluate(&[p],&h,"u",1,1,lookup).epistemic,Some(Belnap::Unknown));
        }
        assert_eq!(evaluate(&[original.clone()],&h,"u",1,1,|_|None).status,AssessmentStatus::SystemError);
        assert_eq!(evaluate(&[original.clone(),original],&h,"u",1,1,lookup).status,AssessmentStatus::SystemError);
    }
    #[test]
    fn ambiguity_is_not_epistemic_and_duplicates_fail() {
        let h=ram("16 GB");
        let mut p=proposition("a","u","Mi laptop tiene 16 GB de RAM.",Interval::unbounded(),Interval::unbounded());
        p.ambiguity=Ambiguity::Ambiguous;
        let a=evaluate(&[p],&h,"u",0,0,|_|None);
        assert_eq!(a.status,AssessmentStatus::Ambiguous);assert_eq!(a.epistemic,None);
        let data=notes(&[("x","Mi laptop tiene 16 GB o 32 GB de RAM.")]);
        let a=assess_notes(&data,"Mi laptop tiene 16 GB de RAM.");
        assert_eq!(a.status,AssessmentStatus::Ambiguous);assert_eq!(a.candidates.len(),2);
        let data=notes(&[("x","Mi laptop tiene 16 GB de RAM."),("x","Me gusta el té.")]);
        assert_eq!(assess_notes(&data,"Mi laptop tiene 16 GB de RAM.").status,AssessmentStatus::SystemError);
    }
    #[test]
    fn registry_rejects_bad_types_and_forged_cardinality() {
        let mut bad=ram("16 GB");bad.value=Value::Beverage(Beverage::Tea);
        assert!(!bad.valid());assert_eq!(directed(&bad,&bad),Direction::Invalid);
        bad.value=Value::Bytes(1);bad.predicate=Predicate::Unregistered;
        assert_eq!(bad.cardinality(),Cardinality::Unknown);assert!(!bad.valid());
        let mut json=serde_json::to_value(ram("16 GB")).unwrap();
        json["cardinality"]=serde_json::json!("MULTI_VALUED");
        assert!(serde_json::from_value::<FormalClaim>(json).is_err());
    }
    #[test]
    fn compound_queries_need_joint_evidence_and_do_not_explode() {
        let a=proposition("a","u","Mi laptop tiene 16 GB de RAM.",Interval::unbounded(),Interval::unbounded());
        let b=proposition("b","u","Mi laptop tiene 32 GB de RAM.",Interval::unbounded(),Interval::unbounded());
        let p=[a,b];let lookup=|id:&str|p.iter().find(|p|p.id==id).map(|p|p.evidence.span.clone());
        let h=Formula::Atom(ram("16 GB"));let unknown=Formula::Atom(claim("Me gusta el té."));
        let and=Formula::All(vec![h.clone(),unknown.clone()]);
        let r=evaluate_formula(&p,&and,"u",1,1,lookup);
        assert_eq!(r.epistemic,Some(Belnap::Refuted));assert!(r.support_ids.is_empty());
        let or=Formula::Any(vec![h.clone(),unknown]);
        let r=evaluate_formula(&p,&or,"u",1,1,lookup);
        assert_eq!(r.epistemic,Some(Belnap::Supported));assert!(r.refute_ids.is_empty());
        let neg=Formula::Not(Box::new(h));
        assert_eq!(evaluate_formula(&p,&neg,"u",1,1,lookup).epistemic,Some(Belnap::Contradictory));
        let empty=Formula::All(vec![]);
        assert_eq!(evaluate_formula(&p,&empty,"u",1,1,lookup).status,AssessmentStatus::InvalidInput);
    }
    #[test]
    fn exhaustive_two_value_direction_property() {
        // Exhaustive small finite domain, no new dependency required.
        for a in [ram("16 GB"),ram("32 GB")] {
            for b in [ram("16 GB"),ram("32 GB")] {
                for e in [a.clone(),a.negated()] {
                    for h in [b.clone(),b.negated()] {
                        assert_eq!(compatibility(&e,&h),compatibility(&h,&e));
                        let r=directed(&e,&h); let n=directed(&e,&h.negated());
                        assert_eq!(n,match r {Direction::Support=>Direction::Refute,Direction::Refute=>Direction::Support,_=>Direction::Unknown});
                    }
                }
            }
        }
    }
    #[test]
    fn assessment_serialization_preserves_non_epistemic_state() {
        let a=Assessment::disabled(); let j=serde_json::to_value(&a).unwrap();
        assert_eq!(j["status"],"DISABLED"); assert!(j["epistemic"].is_null());
        let a=assess_notes(&[],"Mi laptop tiene 16 GB de RAM."); let j=serde_json::to_value(&a).unwrap();
        assert_eq!(j["status"],"EVALUATED");assert_eq!(j["epistemic"],"UNKNOWN");
        assert_eq!(serde_json::from_value::<Assessment>(j).unwrap(),a);
    }
}
