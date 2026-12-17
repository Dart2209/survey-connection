# Survey Connection Requirements

## Real-world problem

Clients struggle to find suitable, available and trustworthy professional land surveyors. Surveyors need a centralized platform to present services and operating locations.

## Objectives

- Support secure registration for clients and surveyors.
- Let administrators verify surveyors.
- Enable location and service discovery.
- Support a traceable client-to-surveyor request workflow.
- Provide reviews only after completed requests.

## Intended users

- Super Admin: manages users, verification, services, locations and oversight.
- Surveyor: manages profile, services, locations, documents and assigned requests.
- Client: searches surveyors, creates requests and submits eligible reviews.

## Functional requirements

FR-01 Public registration creates only Client or Surveyor accounts.
FR-02 New surveyors start in PENDING_VERIFICATION.
FR-03 Only Super Admin can verify, reject or suspend surveyors.
FR-04 Public discovery exposes only VERIFIED and ACTIVE surveyors.
FR-05 Surveyors can associate multiple services and locations.
FR-06 Clients can create requests for eligible surveyors.
FR-07 Request ownership is enforced for clients and surveyors.
FR-08 Status transitions follow allowed workflow rules.
FR-09 Reviews require a completed request and are unique per request.
FR-10 Administrative and request changes are audited.

## Assumptions and limitations

- Initial location hierarchy is designed for Rwanda but does not claim to contain an official verified dataset.
- Administrator verification is an application workflow, not government accreditation.
- Local development uses SQLite for immediate demonstration; PostgreSQL is the production target.
- Document storage is metadata-ready and can be replaced by S3-compatible storage.
