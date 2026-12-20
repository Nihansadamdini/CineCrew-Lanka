# Talent Management & Shared Media Module Guide 

## 1. Module Overview

The **Talent Management & Shared Media Module** enables Sri Lankan actors, performers, and creative talent to build structured, searchable profiles while providing casting directors and production teams with verified, PDPA-compliant talent discovery. It also provides a **Reusable Photo Upload Service** shared across Talent, Vendor, and Location modules.

### Key Capabilities

* **Talent Profile Management:** Full CRUD lifecycle for stage names, playable age ranges (`age_min`–`age_max`), height, Sri Lankan districts, spoken languages, performance skills, biography, and past credits.
* **Dynamic Profile Completion Scoring:** Automated 0–100% profile completeness calculation across 10 core fields and portfolio media to encourage high-quality profiles for AI Casting vector indexing.
* **Sri Lanka PDPA Privacy Enforcement:** `public_email` and `public_phone` fields are automatically masked (`None`) for unauthenticated visitors and non-owner peers, remaining visible only to the profile owner, verified casting directors, and administrators.
* **Reusable Photo Upload Service (`/api/v1/photos`):** Polymorphic media attachment supporting `talent`, `vendor`, and `location` entities with JPEG/PNG/WebP validation, 5 MB file size caps, primary cover photo promotion, and safe file cleanup.
* **Synthetic Seed Dataset (`database/seed_data/seed_talents.py`):** Reproducible generator creating 50 Sri Lankan talent profiles across 15 districts with trilingual combinations (Sinhala, Tamil, English) and diverse performance skills.

---

## 2. Database Schema & Entity Relationships

### 2.1 `talent_profiles` Table

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `Integer` | Primary Key, Auto-increment | Unique talent profile identifier |
| `user_id` | `Integer` | Foreign Key (`users.id`), Unique | Links 1-to-1 with authenticated user |
| `stage_name` | `String(120)` | Not Null, Indexed | Public screen/stage name |
| `gender` | `Enum` | `Male`, `Female`, `Non-Binary`, `Other` | Casting demographic filter |
| `age_min` / `age_max` | `Integer` | `1–100`, `age_max >= age_min` | Playable character age range |
| `height_cm` | `Float` | Nullable (`50.0–250.0`) | Height in centimeters |
| `district` | `String(60)` | Not Null, Indexed | Sri Lankan district (e.g., Colombo, Kandy, Galle) |
| `languages` | `JSON` | Not Null (List of strings) | Spoken languages (Sinhala, Tamil, English) |
| `skills` | `JSON` | Not Null (List of strings) | Acting, dance, stunt, and vocal skills |
| `bio` / `past_work` | `Text` | Nullable | Artist biography and production credits |
| `public_email` / `public_phone` | `String` | Nullable (PDPA-masked) | Optional direct contact details |
| `profile_completion` | `Integer` | Default `0` (0–100%) | Computed profile completeness score |
| `is_verified` / `is_active` | `Boolean` | Default `False` / `True` | Admin verification badge & directory visibility |


### 2.2 `photos` Table (Polymorphic Media Storage)

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `Integer` | Primary Key | Unique media identifier |
| `uploaded_by` | `Integer` | Foreign Key (`users.id`) | User who uploaded the file |
| `entity_type` | `Enum` | `talent`, `vendor`, `location` | Target module category |
| `entity_id` | `Integer` | Not Null, Indexed | Target record ID in the respective table |
| `file_url` | `String(500)` | Not Null | Served static URL (`/uploads/<type>/<id>/<uuid>.ext`) |
| `mime_type` / `file_size_bytes` | `String` / `Integer` | Not Null | Validated image type and byte size (<= 5 MB) |
| `is_primary` | `Boolean` | Default `False` | Cover photo flag (auto-assigned on first upload) |

---

## 3. REST API Reference

### 3.1 Talent Endpoints (`/api/v1/talents`)

* **`POST /api/v1/talents/`** *(Role: `talent`)* — Creates the authenticated user's talent profile (1 profile per user) and triggers background AI vector synchronization.
* **`GET /api/v1/talents/`** *(Public / Optional Auth)* — Lists active talent profiles with filtering by `district`, `gender`, `min_age`, `max_age`, and `verified_only`. Applies PDPA contact masking automatically.
* **`GET /api/v1/talents/me`** *(Role: `talent`)* — Retrieves the logged-in user's full profile with unmasked contact fields and completion score.
* **`PUT /api/v1/talents/me`** *(Role: `talent`)* — Partially updates profile details, recalculates `profile_completion`, and re-indexes embeddings.
* **`GET /api/v1/talents/{talent_id}`** *(Public / Optional Auth)* — Fetches a single profile with attached gallery photos and PDPA privacy filtering.

### 3.2 Shared Photo Upload Endpoints (`/api/v1/photos`)

* **`POST /api/v1/photos/upload`** *(Multipart Form)* — Accepts `entity_type`, `entity_id`, optional `caption`, `is_primary`, and `file` (`JPEG`, `PNG`, or `WebP`, max 5 MB).
* **`GET /api/v1/photos/{entity_type}/{entity_id}`** — Lists all photos ordered by primary cover first, then display order.
* **`PATCH /api/v1/photos/{photo_id}/primary`** — Promotes a selected photo to primary cover image.
* **`DELETE /api/v1/photos/{photo_id}`** — Deletes the database record and disk file, automatically promoting the next photo if the primary image was removed.

---

## 4. UI/UX Architecture & Screen Flow

```text
+-------------------------------------------------------------------------+
| CineCrew Lanka Sidebar |  [ Talent Directory (50) ] [ My Profile & Dash ]|
+------------------------+------------------------------------------------+
| - Dashboard            |  [ Search name/skill ] [ District v] [Gender v] |
| - My Production        |  +---------------+  +---------------+          |
| > Talent Directory     |  |  [ Avatar ]   |  |  [ Avatar ]   |          |
| - AI Casting Assistant |  | Kasun Perera  |  | Kavindi Silva |          |
| - Bookings             |  | Colombo · 5y  |  | Galle · 3y    |          |
| - Production Board     |  | [Skills Tags] |  | [Skills Tags] |          |
|                        |  | [View Profile]|  | [View Profile]|          |
|                        |  +---------------+  +---------------+          |
+------------------------+------------------------------------------------+

5. Key Frontend Components

1. TalentPage (features/talent/pages/talent-page/talent-page.ts):
	• Directory Tab: Real-time client-side search across stage names, skills, languages, and Sri Lankan districts, paired with Canvas-based monogram fallbacks for missing images.
	• Profile Detail Modal: Displays full biography, playable age range, height, past credits, photo strip, and PDPA-protected contact status.
	• My Talent Profile & Dashboard Tab: Displays the live 0–100% completion progress bar, embeds <app-photo-uploader>, and provides the registration/edit form.
2. PhotoUploaderComponent (shared/components/photo-uploader/photo-uploader.component.ts):
	• Reusable standalone Angular widget configured via @Input() entityType and @Input() entityId for seamless integration by both Member 4 (Talent) and Member 5 (Vendors & Locations).


6. User Manual (Step-by-Step Guide)

For Talent Users (Actors & Performers)

1. Navigate to Talent Directory: Select Talent Directory from the left navigation sidebar (/talent).
2. Create Your Profile: Click the My Talent Profile & Dashboard tab, fill in your Stage Name, Gender, Playable Age Range, District, Languages, Skills, Biography, and Past Credits, then click Create Profile.
3. Upload Portfolio Headshots: Once your profile is created, use the Portfolio & Gallery Photos box at the top of your dashboard to upload .jpg, .png, or .webp images (up to 5 MB each). Click Set Primary on your main headshot to feature it in directory searches.
4. Monitor Profile Completeness: Check the gold progress bar at the top of your dashboard—aim for 100% Complete to maximize visibility in AI Casting searches.

For Casting Directors & Production Teams

1. Browse & Filter Talent: Open Talent Directory to view verified Sri Lankan performers. Use the search box or District and Gender dropdowns to narrow down candidates.
2. Inspect Full Profiles: Click View Full Profile on any talent card to review their portfolio gallery, spoken languages, height, and production credits.
3. Contact Talent Safely: Verified directors and administrators can view shared direct contact details inside the profile modal in accordance with Sri Lanka PDPA guidelines.