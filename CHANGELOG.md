# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/)
and this project adheres to the following versioning pattern:

Given a version number MAJOR.MINOR.PATCH, increment:

- MAJOR version when the **API** version is incremented. This may include backwards incompatible changes;
- MINOR version when **breaking changes** are introduced OR **new functionalities** are added in a backwards compatible manner;
- PATCH version when backwards compatible bug **fixes** are implemented.


## [Unreleased]
### Added
- StrTedRequest and StrTedReversal resources, with their logs
- StrInternalRequest, StrExternalRequest, StrInstitutionRequest, StrInstitutionReversal and StrJudicialRequest resources, with their logs
- StrBacenPayment and StrBacenPaymentRequest resources, with their logs
- StrBalance and StrNotification resources
- StrStatement resource
- StrInternalRequestScheduler and BacenUserPermissionHolmes resources, with their logs
- StrInstitution resource
- StrInternalRequestScheduler update
- STR subscriptions to Event parsing
- StrStatement csv and chunk downloads
### Changed
- Event.log of the typed STR subscriptions and bacen-user-permission-holmes is now their resource Log object instead of a dict: read event.log.request.amount instead of event.log["request"]["amount"] (or .reversal, .payment, .scheduler, .holmes)

## [0.33.0] - 2026-12-18
### Changed
- starkcore to v0.11.0, which uses starkbank-ecdsa v3.0.1 (P-256 and P-384 support, hedged RFC 6979 nonces and low-S signatures; secp256k1 keys keep working as before)

## [0.32.0] - 2026-12-15
### Added
- PublicKey resource with query and page methods
### Changed
- starkcore to v0.10.0, which verifies signatures against every Stark public key the API lists (up to 10), not only the newest

## [0.31.0] - 2026-12-01
### Added
- template_replacements parameter to CreditNote, as a creditnote.TemplateReplacements subresource
- IssuingCard update_multi function
- holder_name, holder_tax_id and holder_external_id parameters to IssuingCard update function
### Changed
- IssuingCard holder_name, holder_tax_id and holder_external_id are optional, so physical cards can be created without a holder

## [0.30.0] - 2026-11-12
### Added
- dispute_id attribute to PixRequest resource
- PixKeyHolmes.Log sub-resource
- PixKeyHolmes get function

## [0.29.0] - 2026-10-15
### Added
- pixsubscriptionbacenid utility to generate Pix subscription bacenIds
- AiKnowledgeBase, AiVoice, AiSpeech, AiTranscript, AiAgent, AiChat and AiMessage resources
- BusinessAccountRequest resource
- validator_link attribute to IndividualAccountRequest resource
- complement attribute to IndividualAccountRequest address
- IssuingBalance limit and max_limit attributes
- IssuingCard is_pin_defined attribute
- IssuingProduct customer_type attribute
- IssuingPurchase merchant_category_number and confirmed attributes
- IssuingRule schedule and purposes attributes
- IssuingStock embosser_name attribute
- IssuingToken wallet_device_score and wallet_account_score attributes
- MerchantCategory group attribute
### Changed
- IssuingToken created and updated attributes are parsed as datetime
- nominal_amount and amount parameters to conditionally required to CreditNotePreview sub-resource
- starkcore to v0.8.0
### Fixed
- business-rule and enum drift in docstrings across Pix, Issuing and Credit resources
- Subscription installment_start and installment_end parsing when API returns empty strings
### Removed
- IndividualDocument resource and its Log: no API route serves them

## [0.28.0] - 2026-06-24
### Added
- rules and debtor_workspace_id parameters to CreditNote resource
- reason parameter and attribute to PixRequest resource
- before parameter to PixBalance get method
- chunk_count attribute to PixStatement resource
- tax_id filter to PixKey query and page methods
- Statistics sub-resource to PixUser resource
- reference_ids filter to PixChargeback query and page methods
- bacen_id and reference_ids filters to PixDispute query and page methods
- ids filter to PixDispute log query and page methods
- type parameter and attribute to StaticBrcode resource
- expired, data and jws attributes to BrcodePreview resource
- additional method options to PixRequest and type options to DynamicBrcode and PixInfraction
- PixKeyHolmes resource
- PixInternalTransactionReport resource
- log subresource to PixFraud
- IssuingStockRule resource
- BusinessIdentity and BusinessAttachment resources
- PixPullSubscription resource
- PixPullRequest resource
- Deprecated create pix infraction

## [0.27.0] - 2026-06-18
### Added
- birth_date attribute to IndividualAccountRequest and IndividualIdentity resources

## [0.26.0] - 2026-06-15
### Added
- IndividualAccountAttachment resource
### Changed
- IndividualAccountRequest address field to a structured object

## [0.25.0] - 2026-04-08
### Added
- IndividualAccountRequest and AccountRequestAttachment resources

## [0.24.1] - 2026-02-24
### Changed
- starkcore to v0.6.0

## [0.24.0] - 2026-01-13
### Added
- PixDispute resource
- new fields to PixChargeback and PixInfraction resources

## [0.23.0] - 2026-01-06
### Added
- Ledger resource
- LedgerLog resource
- LedgerTransaction resource

## [0.22.0] - 2025-08-27
### Added
- CreditSigner resource
- CreditNote payment method

## [0.21.0] - 2025-06-27
### Added
- subcription and due attribute to BrcodePreview resource

## [0.20.0] - 2025-05-13
### Added
- expand as query parameter to pix key resource

## [0.19.0] - 2025-05-07
### Added
- reason parameter on pix key cancellation resource

## [0.18.0] - 2025-04-23
### Added
- priority to pix request resource
### Fixed
- BrCodePreview status param documentation

## [0.17.0] - 2025-04-04
### Added
- CCB disbursement pdf file (`starkinfra.creditnote.pdf`)
### Fixed
- CreditNote datetime properties

## [0.16.0] - 2025-03-31
### Added
- IssuingBillingTransaction resource
- IssuingBillingInvoice resource

## [0.15.0] - 2025-03-19
### Added
- operator_email and operator_phone to PixInfraction resource

## [0.14.0] - 2024-12-04
### Added
- description to BR Code preview
- data to Dynamic BR Code
### Fixed
- readme

## [0.13.0] - 2024-09-25
### Added
- installment data to IssuingPurchase resource
- pixReversal description

## [0.12.0] - 2024-07-01
### Added
- request methods
### Changed
- starkcore to v0.5.0
### Fixed
- request prefix param

## [0.11.0] - 2024-03-19
### Added
- Update IssuingPurchase

## [0.10.1] - 2023-11-13
### Fixed
- fraud_type parameter to PixInfraction resource

## [0.10.0] - 2023-11-13
### Added
- PixUser resource
- PixFraud resource
- IssuingToken resource
- IssuingTokenLog resource
- IssuingTokenDesign resource
- IssuingTokenRequest sub-resource
- IssuingTokenActivation sub-resource
- method, fraud_type and fraud_id parameters to PixInfraction resource
- bacen_id attribute to PixClaim, PixChargeback, PixInfraction resources
- merchant_category_type, description and holder_id attributes to IssuingPurchase resource
### Changed
- type parameter to PixInfraction resource
- sender_tax_id and receiver_tax_id parameters to DynamicBrcode resource

## [0.9.0] - 2023-06-21
### Added
- metadata attribute to IssuingPurchase resource
### Changed
- starkcore to v0.1.1

## [0.8.0] - 2023-05-11
### Added
- payer_id and end_to_end_id parameter to BrcodePreview resource
- description parameter to StaticBrcode resource
### Changed
- nominal_amount and amount parameter to conditionally required to CreditNote resource

## [0.7.0] - 2023-04-27
### Added
- CreditHolmes resource
- IssuingEmbossingKit resource
- cashier_bank_code attribute to StaticBrcode resource

## [0.6.0] - 2022-12-02
### Added
- product_id attribute to IssuingPurchase resource
- type attribute to IssuingDesign resource

## [0.5.0] - 2022-11-23
### Changed
- IssuingPurchase.Log errors field from JSON to StarkInfra.Error Object
### Added
- IssuingDesign resource
- IssuingStock resource
- IssuingRestock resource
- IssuingEmbossingRequest resource
### Fixed
- identity ids parameter on IndividualIdentityLog

## [0.4.0] - 2022-11-11
### Added
- IndividualIdentity resource

## [0.3.1] - 2022-10-08
### Fixed
- Fixed query() cursor and limit iteration

## [0.3.0] - 2022-08-26
### Changed
- amount to nominal_amount, fine_amount to fine, interest_amount to interest, and discount_amount to discounts on response_due method of DynamicBrcode resource
- settlement parameter to funding_type of Issuing Product resource
- client parameter to holder_type of Issuing Product resource
- CreditNotePreview sub-resource to CreditPreview.CreditNotePreview sub-resource
- agent parameter to flow in PixInfraction and PixChargeback resources
- bank_code parameter to claimer_bank_code in PixClaim resource
- agent parameter to flow on query and page methods in PixInfraction and PixChargeback resources
### Fixed
- JSON body returned from response method of PixRequest resource
- JSON body returned from response method of PixReversal resource
### Added
- key_id, cash_amount, cashier_bank_code and cashier_type attributes to BrcodePreview resource 
- code attribute to IssuingProduct resource
- expand parameter to create method of IssuingHolder resource
- CreditPreview sub-resource
- default to fee, external_id and tags on PixRequest and PixReversal parse method
- BrcodePreview resource
- tags parameter to PixClaim, PixInfraction, Pix Chargeback, DynamicBrcode and StaticBrcode resources
- flow parameter to PixClaim resource
- flow parameter to query and page methods to PixClaim
- tags parameter to query and page methods to PixChargeback, PixClaim and PixInfraction resources
- zip_code, purchase, is_partial_allowed, card_tags and holder_tags attributes to IssuingPurchase resource
- brcode, link and due attributes to IssuingInvoice resource
### Removed
- category parameter to IssuingProduct resource
- bacen_id parameter from PixChargeback and PixInfraction resources
- agent parameter from PixClaim.Log resource

## [0.2.0] - 2022-07-07
### Added
- StaticBrcode resource
- DynamicBrcode resource
- CreditNotePreview sub-resource
- IssuingRule.Method sub-resources
- IssuingRule.Country sub-resources
- IssuingRule.Category sub-resources
- parse method to IssuingPurchase resource
- response method to PixRequest, PixReversal and IssuingPurchase resources
- nominal_interest attribute to CreditNote resource
### Removed
- IssuingAuthorization resource
- bank_code attribute from PixReversal resource
### Changed
- IssuingBin resource to IssuingProduct
- fine and interest attributes to return only on CreditNote.Invoice sub-resource
- expiration in the CreditNote resource from returned-only to optional parameter
- Creditnote.Signer sub-resource to CreditSigner resource

## [0.1.1] - 2022-06-09
### Fixed
- validation for masked dates and datetimes

## [0.1.0] - 2022-06-03
### Added
- credit receiver's billing address on CreditNote
### Fixed
- after and before parameter types on query and page methods

## [0.0.7] - 2022-05-23
### Added
- CreditNote.Signer sub-resource
- CreditNote.Invoice sub-resource
- CreditNote.Transfer sub-resource
- issuinginvoice.log.get() function
- Webhook resource to receive Events
- merchant_fee atribute to IssuingPurchase
### Changed
- rules parameter from IssuingCard and IssuingHolder objects returned from the 
  API changed from a list of dictionaries to a list of IssuingHolder objects
- CreditNote.transfer parameter to payment and payment_type
- BrcodeCertificate resource name to PixDomain
- InfractionReport resource name to PixInfraction
- ReversalRequest resource name to PixChargeback
- PixInfraction and PixChargeback to post in batches
- delete methods name to cancel

## [0.0.6] - 2022-05-04
### Added
- BrcodeCertificate resource for Indirect and Direct Participants

## [0.0.5] - 2022-05-02
### Added
- PixDirector resource for Indirect and Direct Participants

## [0.0.4] - 2022-05-01
### Added
- expand parameter to issuingholder.get()
- PixClaim resource for Indirect and Direct Participants
- PixKey resource for Indirect and Direct Participants
- InfractionReport resource for Indirect and Direct Participants
- ReversalRequest resource for Indirect and Direct Participants
- event.get(), event.query(), event.page(), event.delete() and event.update() functions
- Event.Attempt sub-resource to allow retrieval of information on failed webhook event delivery attempts

## [0.0.3] - 2022-04-22
### Added
- CreditNote resource for money lending with Stark Infra's endorsement
- IssuingAuthorization resource for Sub Issuers
- IssuingBalance resource for Sub Issuers
- IssuingBin resource for Sub Issuers
- IssuingCard resource for Sub Issuers
- IssuingHolder resource for Sub Issuers
- IssuingInvoice resource for Sub Issuers
- IssuingPurchase resource for Sub Issuers
- IssuingTransaction resource for Sub Issuers
- IssuingWithdrawal resource for Sub Issuers

## [0.0.2] - 2022-03-15
### Added
- PixRequest resource for Indirect and Direct Participants
- PixReversal resource for Indirect and Direct Participants
- PixDirector resource for Indirect and Direct Participants
- PixBalance resource for Indirect and Direct Participants
- PixStatement resource for Direct Participants
- Event resource for webhook receptions

