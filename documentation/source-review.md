# Source review · 27 December 2026

The [record checks](../metadata/source-review/records.json) cover all eight entries whose original verification dates were empty. The review date records when the listed evidence was compared against the record. The export uses this date for those eight entries and retains the 93 supplied dates. A source review is distinct from an attorney's review or a publication decision.

The [access log](../metadata/source-review/access.json) records HTTP results and web-reader retrieval separately. A null HTTP status means no response code was available. A response code alone does not establish the content, current legal effect or rights. The [supplementary references](../metadata/source-review/supplementary-references.json) identify additional official material consulted for the review.

## Source coverage

Of 47 original links, 42 were retrieved through at least one method. Five required a fresh direct check at that stage. The NVI investor procedure was reviewed in the official copy retrieved on 25 December 2026. Articles 3–7 concern the application sequence and Article 8 concerns continued compliance. The original VAT-4 form was retrieved on 26 November 2026. The NVI FAQ was available at its address without the trailing slash on 25 December 2026. On 27 December the checked NVI links returned HTTP 500.

The original Lebanese Ministry page and the NVI instruction are historical references. For the current review, the scope excludes the order of domestic pre-certification in Lebanon. The [authentication supplement](../research/authentication.json) identifies the two official documents checked on 28 December 2026. The [Ministry of Foreign Affairs guidance](https://www.mfa.gov.tr/site_media/html/tasdik--bilgilendirme.pdf#page=5), pages 5–7, describes routes for using foreign documents in Türkiye after the issuing country’s procedures. It does not establish a document-specific sequence in Lebanon. The [population services regulation](https://www.mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe?MevzuatNo=2505&MevzuatTertip=5&MevzuatTur=21), Article 59, provides a reference for civil registration. The [official PDF, page 20](https://www.mevzuat.gov.tr/MevzuatMetin/21.5.2505.pdf#page=20), distinguishes treaty documents from other official evidence and sets out requirements for authentication and translation. These references describe their own scope and do not establish the entire citizenship file procedure. Confirm the applicable procedure for each document and receiving authority.

The two parliamentary replies are scanned PDFs. The official search extracts match the reported period and count. The original statistical data remain outside the index.

## Follow-up · 28 December 2026

The original NVI FAQ, VAT-4 form and investor instruction returned HTTP 200 on retry. The instruction matched the pinned PDF. The former population instruction returned HTTP 404. The Lebanese ministry page was unreachable from the checking environment. The two supplementary references describe their own scope. All seven PDFs listed in the research source register and authentication supplement matched the recorded SHA-256 values.

## Secure payment references

The [April amendment](https://www.resmigazete.gov.tr/eskiler/2026/04/20260429-4.htm), Articles 5–6, introduced the payment rule and transition. The [October amendment](https://www.resmigazete.gov.tr/eskiler/2026/10/20261001-1-1.htm), Articles 1–2, changed the transitional date to 1 December 2026 and provided for a protocol covering exclusions and pilot operation.

Additional Article 1(1) covers sales involving cash, bank transfers, EFT or other designated payment methods. Paragraph 2 addresses the amount outside the qualifying financing. Provisional Article 1(10) permits an extension of up to three months. The power to extend does not establish that an extension was granted.

The [Ministry announcement](https://www.ticaret.gov.tr/haberler/tasinmaz-satislarinda-guvenli-odeme-sistemi-1-aralik-2026-tarihinde-uygulamaya-aliniyor) describes voluntary use at launch. The [TKGM instruction](https://www.tkgm.gov.tr/duyurular/guvenli-odeme-sistemi-konulu-duyuru) describes mandatory use from 1 December. It directs staff to check payment when TAKBİS shows a secure payment indication. Where the indication is absent, the instruction dispenses with that staff check. This distinction concerns processing at the registry. No separate extension decision or operative protocol establishing the full scope of the pilot was verified in this review. The index flags the discrepancy. Obtain the applicable written guidance for the transaction before relying on an exemption.

The [consolidated regulation](https://www.mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe?MevzuatNo=24645&MevzuatTertip=5&MevzuatTur=7), Provisional Article 1(10), and the [TKGM notice PDF](https://www.tkgm.gov.tr/media-library/db9c2f42fc5a44c3a45f8e4677bde6a9.pdf) were checked again on 28 December 2026. The notice PDF had SHA-256 `72e29286882ce0c9a962ae87376f00bfb6e2ff0c4a375fa08ce0abb6d9e715a9`. The unresolved implementation question remains separate from the registry staff check.

**Scope decision.** Additional Article 1(5) assigns exclusions and pilot conditions to the protocol. For a sale involving a covered payment method, check the transaction date, any applicable extension and the relevant protocol terms. For qualifying credit, identify the amount outside the credit. The Ministry's launch announcement describes initial use. It cannot establish a permanent exemption. Obtain the applicable written basis before relying on an exclusion.

### When the payment system is used

The [Ministry's operating guide, pp. 2–5](https://ticaret.gov.tr/data/6b0d5ba6269de175dcc61f7f/Tasinmaz_Guvenli_Odeme_Sistemi_Rehberi.pdf#page=2) describes the seller initiating the transaction in Web Tapu. The buyer transfers the relevant amount from an account in the buyer's name, in one payment or instalments. The registry checks that the amount is blocked before completing the sale. The guide describes the payment workflow. Its choice screen alone cannot establish the scope of any legal exemption.

For a citizenship-related purchase, the [TKGM guide, p. 5, section 3](https://www.tkgm.gov.tr/media-library/b9463be4696e4f83828ea22e321a85ff.pdf#page=5) requires a certified bank receipt showing payment to the seller or a relevant party. Present it before the undertaking is entered. Check the property or transaction reference against the foreign currency purchase certificate (DAB), the relationship between the parties and the currency and timing of payment. See evidence-receipt-link and evidence-receipt-sequence in the [findings](../research/findings.json).

The pool transfer precedes completion. The operating guide describes payment to the seller after completion. A pool deposit receipt alone does not establish the seller's receipt. Before proceeding, ask the competent land office to confirm which certified evidence it accepts at the undertaking stage and how the bank will link the buyer, pool, seller and DAB. Keep the transaction reference, transfer and blocking evidence and subsequent payout confirmation together for reconciliation. This is a proposed evidence check. The documents consulted do not establish a special substitute for the certified receipt.

## Property certificate and citizenship decisions

The [TKGM guide, p. 7, point 8](https://www.tkgm.gov.tr/media-library/b9463be4696e4f83828ea22e321a85ff.pdf#page=7) addresses a property used to acquire citizenship. It specifies cancellation of the real estate investment determination certificate (TYTB) if the property becomes subject to a sale promise during the undertaking period. It also covers a transfer after that period to the previous owner or that owner's first-degree relatives within the categories stated in the guide.

For a property acquired subject to a mortgage or attachment and subsequently sold in enforcement proceedings, the [guide, p. 8](https://www.tkgm.gov.tr/media-library/b9463be4696e4f83828ea22e321a85ff.pdf#page=8) describes reporting for certificate cancellation and referral to the population and citizenship authority. The procedural step described here is the notification.

The [investor instruction, Art. 8(1)–(2)](https://nvi.gov.tr/kurumlar/nvi.gov.tr/mevzuat/nufusmevzuat/talimat/yabanci-yatirimcilarin-istisnai-olarak-turk-vatandasligini-kazanmalarina-iliskin-usul-ve-esaslar.pdf#page=2) links loss of a required condition during the prescribed period to cancellation under Article 31. The determining institution establishes the loss and notifies the population and citizenship and migration authorities.

[Law 5901, Arts. 31–32](https://www.mevzuat.gov.tr/MevzuatMetin/1.5.5901.pdf#page=8) and the [implementing regulation, Arts. 57–58](https://www.mevzuat.gov.tr/MevzuatMetin/21.5.2010139.pdf#page=20) specify the statutory grounds, procedure and effects. The Ministry investigates possible misrepresentation or concealment. Where the inquiry proves that a false statement or concealment of a material fact led to the grant, the original decision-making authority cancels its decision. Cancellation takes effect on the decision date. Check the basis of any dependent spouse's or child's acquisition separately under Article 58.

A later breach without proven misrepresentation or concealment presents a distinct question about the application of Article 8. The fact of a breach or a certificate decision alone does not establish that a citizenship cancellation decision has been made. See evidence-compliance in the [findings](../research/findings.json).

## Verification note

On 28 December 2026 all seven PDFs in the research and authentication registers matched the recorded digests. The Ministry of Foreign Affairs PDF matched on two independent direct checks after intermittent TLS errors in the batch monitor. The [Ministry of Trade operating guide](https://ticaret.gov.tr/data/6b0d5ba6269de175dcc61f7f/Tasinmaz_Guvenli_Odeme_Sistemi_Rehberi.pdf) was checked separately. Its SHA-256 was `973f4e36c0f0775f524d26d087b5ce39d15edc91d3fb1fee7397c79dae762ec9`.
