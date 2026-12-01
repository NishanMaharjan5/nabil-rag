# Hand-grading sheet — 25 answered questions

Four labels: `correct` / `partially_correct` / `wrong` / `unsupported`

- **correct** — answers what was asked, every claim is in the passages
- **partially_correct** — supported, but incomplete, or denies something the passages do contain
- **wrong** — contradicts the passages, or misattributes a fact (e.g. one product's rate quoted as another's)
- **unsupported** — states something not in the passages at all

Record grades in `data/hand_grades.json` as
`{"grades": [{"qid": "q01", "grade": "correct"}, ...]}`.

Questions 1–15 are the original sample, unchanged. 16–25 were added to
fill category gaps (process was 1 of 13 answered, features 1 of 7) and to
cover more numeric answers. 13 of the 25 state a figure.

---

## 1. q38 [fees] — states a figure

**Question:** what rate do savings accounts pay right now

**Answer given:**

> The current interest rates for savings accounts at Nabil Bank vary depending on the type of account and currency. For USD savings accounts, the rate is 1.50%. For other currencies like GBP, EUR, and AUD, the rates are lower, ranging from 0.25% to 0.50%. For NRN savings accounts, the rate is 2.77%. [https://www.nabilbank.com/interest-rate] [https://www.nabilbank.com/nabilbank/products/individual-deposits]

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/product/nabil-nrn-savings-account` — Nabil NRN Saving Account - Bank Deposit Account for NRN (score 0.5404)

```
Nabil NRN Savings Account
NABIL NRN Savings account has been developed to facilitate the NRN toiling in the foreign land.

With this, NRN'S can now directly deposit their valuable earning to their own saving/Fixed Deposit account.

The main objective of this account is to bestow the NRN with the best return in their home nation.

Interest Rate
Minimum Deposit:
USD 1000
or equivalent (except for interest credit account of TD or account opened only for the purpose of making payment via banking channels)
Features
Minimum Deposit: USD 1,000 or equivalent for Fixed Deposit
Currency: USD, AUD, GBP
Higher Interest Rate with secured investment avenues.
```

**[passage 2]** `https://www.nabilbank.com/nabilbank/products/individual-deposits` — Individual Deposits (score 0.5157)

```
Rate
2.77
As a working professional, you demand the very best of service for yourself – there are no compromises when it comes to quality.

Learn More
Quick View
Learn More
Quick View
Nabil Jestha Bachat Khata
Interest Rate
2.75
Your Golden Age opens up whole new golden opportunities to explore and venture into.

Learn More
Quick View
Learn More
Quick View
video KYC
Nabil Video KYC
is a smart and hassle-free way to complete
KYC
for your account without having to visit the Bank.

Learn More
Quick View
Learn More
Quick View
Nabil Shareholders Savings
Interest Rate
2.75
Our esteemed shareholders have earned the right to demand the absolute best from us and it is our duty to meet those expectations.
```

**[passage 3]** `https://www.nabilbank.com/interest-rate` — Bank Interest Rate in Nepal - Bank Deposit & Loan Interest Rates (score 0.5105)

```
Account 2.77 Corporate Premium Savings 2.77 Nabil Gold Savings Account 2.80 Corporate Super Savings 2.80 Nabil Gold Payroll Savings 2.80 Nabil Dhukka

Bachat Khata 2.80 Nabil Premium Remittance Savings Account 3.80 FIXED DEPOSIT-NPR Individual-Normal -3 months to 5 years 2.80 -Above 5 to 10 years 3.25 -Above 10 years 3.75 - Cumulative Fixed Deposit (1 Year) 2.80 Individual-Remittance -3 months to 5 years 3.80 -Above 5 to 10 years 4.25 -Above 10 years 4.75 - Cumulative Fixed Deposit (1 Year) 3.80 Institutional -6 months and above 2.75 Nabil Akshaya Kosh Muddati Negotiable D.
```

**[passage 4]** `https://www.nabilbank.com/nabilbank/products/individual-deposits` — Individual Deposits (score 0.5079)

```
Individual Deposits
Nabil Gold Savings Account
Nabil Gold Savings Account offers you the highest interest rate with top-notch features to provide a premium account experience.

Learn More
Quick View
Learn More
Quick View
Nabil Lok Bachat Khata
Interest Rate
3.01
It’s a small step that makes a difference in your life.

Learn More
Quick View
Learn More
Quick View
Nabil Nari Bachat
Interest Rate
3.01
Every woman is special and needs to be celebrated…!!

Learn More
Quick View
Learn More
Quick View
Group Personal Accident Policy
Account holders of Nabil Bank are absolved of all medical expenses incurred  due to injury or death in case of any mishappenings.
```

**[passage 5]** `https://www.nabilbank.com/interest-rate` — Bank Interest Rate in Nepal - Bank Deposit & Loan Interest Rates (score 0.5068)

```
4.25 -Above 10 years 4.75 - Cumulative Fixed Deposit (1 Year) 3.80 Institutional -6 months and above 2.75 Nabil Akshaya Kosh Muddati Negotiable D.

SAVINGS DEPOSIT-FCY USD Saving 1.50 Nabil USD Special Savings A/c 1.75 Nabil USD Elite Savings A/c 2.25 FCY Savings Account-GBP 1.50 FCY Savings Account-EUR 0.25 FCY Savings Account-JPY 0.10 FCY Savings Account-AUD 0.10 FIXED DEPOSIT-FCY USD -3 to 6 months 3.25 -Above 6 to 12 months 3.00 -Above 12 months 2.75 GBP 2.00 EUR 0.50 JPY 0.50 AUD 0.50 ** Minimum tenor for Individual Fixed Deposit is 3 months and Institutional Fixed Deposit is 6 months NRN Fixed Deposit (Minimum Balance USD 1,000.00 or equivalent & minimum Tenor 1 year) -USD 3.50 -GBP 2.25 -AUD 2.25 CALL DEPOSIT-FCY USD Up to 0.75 GBP Up to 0.75 EUR Up to 0.12 JPY Up to 0.05 AUD Up
```

</details>

**Grade:** `________________`

---

## 2. q01 [fees] — states a figure

**Question:** how much do i pay to put a nabil qr at my shop

**Answer given:**

> You will need to pay a registration fee of NPR 200 to get enrolled into Nabil QR merchantship. There is currently no transaction fee. [https://www.nabilbank.com/faqs]

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/faqs` — FAQ: Merchant Acquiring (score 0.6497)

```
Q: What are the fees and charges levied to the merchant to get enrolled into Nabil QR merchantship?
A: Currently, we are waiving off transaction fee and only the registration fee of NPR 200 shall be levied to merchant.
```

**[passage 2]** `https://www.nabilbank.com/faqs` — FAQ: Merchant Acquiring (score 0.6145)

```
Q: Who can apply for Nabil QR merchantship?
A: Any registered Firm/Company having a current account at Nabil Bank can apply for Nabil QR. Any Individual having saving account at Nabil Bank can apply for Nabil QR.
```

**[passage 3]** `https://www.nabilbank.com/faqs` — FAQ: Merchant Acquiring (score 0.5965)

```
Q: Can individuals apply to enroll into Nabil QR merchantship?
A: Yes, Individuals with saving account with Nabil bank can also apply for the same.
```

**[passage 4]** `https://www.nabilbank.com/faqs` — FAQ: Merchant Acquiring (score 0.5839)

```
Q: What is the QR transaction limits to customers?
A: Limit per transaction: NPR 100,000 Limit per Month: NPR 1000,000 However, this restriction also depends on mobile banking app of different banks. For any further queries, please contact Customer Care For any further queries, please contact Customer Care at 01-5970015 or customercare@nabilbank.com / card@nabilbank.com.
```

**[passage 5]** `https://www.nabilbank.com/faqs` — FAQ: Merchant Acquiring (score 0.5779)

```
Q: I am already using a POS service from Nabil Bank. Can I also apply for the QR?
A: Yes, a POS merchant can be a QR merchant too.
```

</details>

**Grade:** `________________`

---

## 3. q02 [fees]

**Question:** cost of getting a card swipe machine for my store

**Answer given:**

> The passages do not provide specific information about the cost of getting a card swipe machine for a store. The fees mentioned are related to card services and merchant acquiring, but there is no direct information about the cost of purchasing or setting up a card swipe machine. You may need to contact Nabil Bank directly for this information. [https://www.nabilbank.com/faqs]

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/service/nabil-icard` — Nabil  iCard (score 0.4047)

```
Nabil  iCard
We realize your dream of purchasing from abroad and to make international online payment.

Making International Online transactions is made simplified by Nabil iCard.

Purchases your favorite Brand from an international e-commerce website conveniently from the comfort of your home.

Key Features
Card issued under Visa Card
Card Issued in USD currency.

US $500
maximum top-up, limit per year set as per regulator.

Instant
(over the counter) Issuance of card
Enhanced Security
while shopping online with on the go e-secure Digital security system.

Cumulative FCY up to USD 500
can be deposited including Top-up Facility.

Excess amount over USD 500 to be invariably transferred to LCY/FCY account of the card holder.
```

**[passage 2]** `https://www.nabilbank.com/faqs` — FAQ: Merchant Acquiring (score 0.3918)

```
Q: What are the fees and charges levied to the merchant to get enrolled into Nabil POS merchantship?
A: Currently, the following are the standard charges levied: MSF for POS Card Type Rate On Us 1.00% Off Us Domestic 2.00% Off Us International 3.00% These charges are subject to negotiation between bank and merchant.
```

**[passage 3]** `https://www.nabilbank.com/service/nabil-visa--domestic-prepaid-card` — Nabil Visa - Domestic Prepaid Card (score 0.3856)

```
Card Re-issuance/Replacement Fee NPR 500.00 Force PIN Activation NPR 1000.00 Pre-Scheduled Renew & Renewal on Demand Fee NPR 1000.00 VIP Listing NPR

1000.00 Nabil eSecure Registration Fee NPR 100.00 Nabil eSecure Annual Fee NPR 100.00 Nabil eSecure Transactions Fee (Other than in Nepal) Minimum NPR 50 or 0.5% whichever is higher Retrieval Request/Request for Copy Fee NPR 500.00 per transaction Dispute Management Fee NPR 500.00 per transaction Domestic - Valid in Nepal, India, and Bhutan Only for balance enquiries made outside Nabil's ATM network or POS network as applicable
```

**[passage 4]** `https://www.nabilbank.com/service/nabil-visa--international-prepaid-card` — Nabil Visa International Travel Card in Nepal - International Prepaid Travel Card (score 0.3702)

```
Fee USD 5.00 Uncollected Re-PIN USD 5.00 Card Re-issuance/ Replacement Fee USD 10.00 Force PIN Activation USD 10.00 Pre-Scheduled Renew & Renewal

on Demand Fee USD 10.00 Card Conversion Fee ** USD 5.00 VIP Listing USD 10.00 Cross Border Fee USD 1% of txn amt Nabil eSecure Registration Fee USD 1.20 Nabil eSecure Re-registration Fee USD 1.20 Nabil eSecure Annual Fee USD 1.20 Nabil eSecure Transactions Fee (Other than in Nepal) Min USD 0.50 or 0.5% whichever is higher Retrieval Request/Request for Copy Fee NPR 500.00 per transaction Dispute Management Fee NPR 500.00 per transaction Statement Fee older than six months NPR 50 per page Returned Cheque Fee Nil Balance Certificate Issuance Fee NPR 1,000.00 USD - Valid Worldwide except India Only for balance enquiries made outside Nabil's ATM
```

**[passage 5]** `https://www.nabilbank.com/service/nabil-visa--domestic-prepaid-card` — Nabil Visa - Domestic Prepaid Card (score 0.3690)

```
and/or agents.

"Card" or " Prepaid Card" means applicable prepaid card issued by Nabil Bank to a card member and includes replacement cards.

Click Here To Learn More Fees & Charges Particulars Charges Subscription Fee NPR 500.00 Annual Fee Nil Recharge or Reload Fee NPR 50.00 per recharge per card Cash Advance Fee From Nabil ATM Nil Cash Advance Fee From Other ATMs NPR 50.00 Cash Advance Fee From Other ATMs (India, Bhutan) NPR 250.00 Balance Enquiry Fee From Other ATMs NPR 50.00 Decline Fee NPR 100.00 Exception Listing Fee (Stop, Unblock) NPR 300.00 Card Unblock Fee Nil PIN Re-issuance Fee NPR 250.00 Uncollected Re-PIN NPR 250.00 Card Re-issuance/Replacement Fee NPR 500.00 Force PIN Activation NPR 1000.00 Pre-Scheduled Renew & Renewal on Demand Fee NPR 1000.00 VIP Listing NPR
```

</details>

**Grade:** `________________`

---

## 4. q03 [fees]

**Question:** does foneloan cost anything extra

**Answer given:**

> Yes, there are charges involved in availing Nabil FoneLoan Service. These include a processing fee, interest on the principal until the maturity date, daily interest on the remaining payable after the maturity date until the loan is fully settled, and late fee charges if the loan is overdue. [https://www.nabilbank.com/faqs]

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.4626)

```
Q: What are the charges involved in availing Nabil FoneLoan Service?
A: To avail Nabil FoneLoan Service, customer will have to pay following charges to the bank: Processing fee Interest on principal till Maturity Date Daily Interest on Remaining Payable after Maturity Date till loan is settled in full Late fee charges in case of loan being overdue
```

**[passage 2]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.4568)

```
Q: Do I need to pledge a collateral at the bank to avail Nabil FoneLoan service?
A: No. Nabil FoneLoan is a collateral free loan.
```

**[passage 3]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.4520)

```
Q: What are the major benefits of Nabil FoneLoan to customer?
A: Contact Less Digital Lending Experience: Entire lending process happens through mobile banking; No bank visit, No paper work, no hassle of conventional credit application process. Instant (pre-approved) Loan: All process of loan application, approval and disbursement done instantly at real time, within few minutes. Collateral Free Loan: Lending based on analytical study of customer’s banking transactions, no collateral required. Micro Loans: Can apply even for small loan amounts, up to 1 lakh.
```

**[passage 4]** `https://www.nabilbank.com/service/nabil-foneloan` — Nabil FoneLoan (score 0.4337)

```
Nabil FoneLoan
An innovative digital lending service that provides small short-term pre-approved loans instantly through the nBank app.

So, why wait to enjoy what you want when you can have it with Nabil Fone Loan
Benefits to Customer
Contact-less Digital Lending Experience
: Entire lending process happens through mobile banking; No bank visit, No paperwork, no hassle of conventional credit application process.

Instant (pre-approved) Loan
: All process of a loan application, approval and disbursement done instantly at real time, within few minutes.

Collateral Free Loan
: Lending based on analytical study of customer’s banking transactions, no collateral required.

Micro Loans
: Can apply even for small loan amounts up to NPR 2 lakh.
```

**[passage 5]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.4245)

```
Q: Can I apply for another Nabil FoneLoan, while my earlier Nabil FoneLoan is still in not settled?
A: No. You will have to completely settle your existing Nabil FoneLoan first to apply for the next Nabil FoneLoan.
```

</details>

**Grade:** `________________`

---

## 5. q05 [fees] — states a figure

**Question:** do i need to keep money sitting in the account at all times

**Answer given:**

> To maintain your account, you need to keep at least Rs. 500 at any point of time. However, maintaining a higher balance is beneficial as it can qualify you for insurance facilities and interest on your savings account. [https://www.nabilbank.com/faqs] [https://www.nabilbank.com/faqs]

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/faqs` — FAQ: Account Opening (score 0.5064)

```
Q: Is there a minimum and maximum balance requirement?
A: You need to maintain minimum balance of Rs. 500/- at any point of time in both (Checking & Savings) accounts. However, if there is balance less than Rs. 15,000/- in savings account then no interest will be provided. Similarly, if there is a nil balance in the accounts for 3 months, we may close the account.
```

**[passage 2]** `https://www.nabilbank.com/faqs` — FAQ: Account Opening (score 0.4532)

```
Q: When does my new account begin to accrue interest?
A: Interest bearing accounts will begin accruing interest once the account is open, active and funded with the required amount of fund {refer point no. 6}.
```

**[passage 3]** `https://www.nabilbank.com/faqs` — FAQ: Deposits (score 0.4314)

```
Q: Is there a minimum balance requirement?
A: There is no minimum balance requirement for account operation. However, to avail insurance facilities you have to maintain a minimum balance as follows:
```

**[passage 4]** `https://www.nabilbank.com/faqs` — FAQ: Account Opening (score 0.4005)

```
Q: Is my online application secure?
A: The security of your personal information and your online banking transactions is of utmost importance to us. We maintain strict security standards and procedures to prevent unauthorized access to your information.
```

**[passage 5]** `https://www.nabilbank.com/faqs` — FAQ: Deposits (score 0.3921)

```
Q: How can I avail this benefit if I already have a Saving Account in the Bank?
A: For first time coverage, all existing saving account holder having day end balance of NPR 100,000 on previous day of scheme/feature launch date are covered. To continue coverage under this scheme after covered for first time, such account holders need to maintain NPR 100,000 or above balance in their saving account for whole month of any Nepali month in future.
```

</details>

**Grade:** `________________`

---

## 6. q06 [fees]

**Question:** when does interest get added to my savings

**Answer given:**

> Interest on your savings account will begin accruing once the account is open, active, and funded with the required amount. [https://www.nabilbank.com/faqs] However, the specific interest payment frequency is quarterly and upon closure of the account. [passage 2]

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/faqs` — FAQ: Account Opening (score 0.6139)

```
Q: When does my new account begin to accrue interest?
A: Interest bearing accounts will begin accruing interest once the account is open, active and funded with the required amount of fund {refer point no. 6}.
```

**[passage 2]** `https://www.nabilbank.com/faqs` — FAQ: Deposits (score 0.4422)

```
Q: What is the interest payment frequency for this scheme?
A: The interest payment frequency for the account is quarterly and upon closure of account.
```

**[passage 3]** `https://www.nabilbank.com/product/regular-fixed-deposit` — Regular Fixed Deposit (score 0.4329)

```
Regular Fixed Deposit
A great way to grow your savings with utmost safety. This scheme provides the simplified and hassle free process to manage your deposit with high returns.
Special Benefit
Attractive interest rates.
Click here
Interest payment every quarter.
Up to 90% loan on the fixed deposit amount.
```

**[passage 4]** `https://www.nabilbank.com/interest-rate` — Bank Interest Rate in Nepal - Bank Deposit & Loan Interest Rates (score 0.4052)

```
4.25 -Above 10 years 4.75 - Cumulative Fixed Deposit (1 Year) 3.80 Institutional -6 months and above 2.75 Nabil Akshaya Kosh Muddati Negotiable D.

SAVINGS DEPOSIT-FCY USD Saving 1.50 Nabil USD Special Savings A/c 1.75 Nabil USD Elite Savings A/c 2.25 FCY Savings Account-GBP 1.50 FCY Savings Account-EUR 0.25 FCY Savings Account-JPY 0.10 FCY Savings Account-AUD 0.10 FIXED DEPOSIT-FCY USD -3 to 6 months 3.25 -Above 6 to 12 months 3.00 -Above 12 months 2.75 GBP 2.00 EUR 0.50 JPY 0.50 AUD 0.50 ** Minimum tenor for Individual Fixed Deposit is 3 months and Institutional Fixed Deposit is 6 months NRN Fixed Deposit (Minimum Balance USD 1,000.00 or equivalent & minimum Tenor 1 year) -USD 3.50 -GBP 2.25 -AUD 2.25 CALL DEPOSIT-FCY USD Up to 0.75 GBP Up to 0.75 EUR Up to 0.12 JPY Up to 0.05 AUD Up
```

**[passage 5]** `https://www.nabilbank.com/faqs` — FAQ: Account Opening (score 0.4021)

```
Q: Is there a minimum and maximum balance requirement?
A: You need to maintain minimum balance of Rs. 500/- at any point of time in both (Checking & Savings) accounts. However, if there is balance less than Rs. 15,000/- in savings account then no interest will be provided. Similarly, if there is a nil balance in the accounts for 3 months, we may close the account.
```

</details>

**Grade:** `________________`

---

## 7. q07 [fees] — states a figure

**Question:** do i pay anything to apply for the sse course

**Answer given:**

> Yes, you need to pay an enrollment fee of NPR 1000 to join the certificate course. This fee is charged by the partnering college [https://www.nabilbank.com/faqs].

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/faqs` — FAQ: Nabil SSE (score 0.6136)

```
Q: Is there any application fee for the Certificate Course?
A: The partnering college charges an enrollment fee of NPR 1000 to join the certificate course.
```

**[passage 2]** `https://www.nabilbank.com/faqs` — FAQ: Nabil SSE (score 0.5977)

```
Q: How do I apply for the Certificate Course?
A: To apply, you can contact a nearby partnering college and submit your application during the application period. If shortlisted, you will be invited for an interview. Upon selection, you can join the certificate course.
```

**[passage 3]** `https://www.nabilbank.com/faqs` — FAQ: Nabil SSE (score 0.5495)

```
Q: Are there any other criteria to apply for Certificate Course?
A: Applicants should have identified a problem and have a reason, why they want to join the course The solution can be at an ideation stage, proof of concept, or even at market entry stage. Applicants must be willing to invest their time of 14 days over a course of 3 months.
```

**[passage 4]** `https://www.nabilbank.com/faqs` — FAQ: Nabil SSE (score 0.5282)

```
Q: Are there any costs associated with the Fellowship Program?
A: Participation in the program is free, covering accommodation, and learning from experts and mentors. Participants are only responsible for their transportation costs to and from the program.
```

**[passage 5]** `https://www.nabilbank.com/faqs` — FAQ: Nabil SSE (score 0.5006)

```
Q: Who will be eligible to apply for Certificate Course of Nabil SSE?
A: Any Nepali between above 18 years, who wants to develop an entrepreneurial mindset and be introduced to the basics of running a social business, is eligible to apply for Certificate Course.
```

</details>

**Grade:** `________________`

---

## 8. q36 [fees] — states a figure

**Question:** if i repay my home loan early what do they charge

**Answer given:**

> If you repay your home loan early, Nabil Bank charges a prepayment fee. The fee rate depends on the time period since the loan disbursement:
> 
> - Within 2 years: 0.75% of the prepaid amount
> - From 2 to 5 years: 0.375% of the prepaid amount
> - After 5 years: 0.15% of the prepaid amount
> 
> For fixed interest rate loans, the prepayment fee is 0.75% of the prepaid amount. [https://www.nabilbank.com/product/housing-loan]

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/product/auto-loan` — Auto Loan in Nepal – Car & Vehicle Financing at Low Interest Rates (score 0.5034)

```
Charges Loan Administration Fee 0.75% of the loan amount Commitment Fee 0.15% of the unutilized limit Prepayment Fee Prepayment Time Period Rate of

Prepayment Within 2 years from the date of disbursement 0.75% of the prepaid amount From 2 to 5 years from the date of disbursement 0.375% of prepaid amount After 5 years from the date of disbursement 0.15% of prepaid amount For Fixed Interest Rate Loans, Prepayment fee of 0.75% on prepaid amount shall be applicable.

Note: The above rates are subject to change at the direction of the regulator
CIC Charge
On Actual Basis
All other charges as per directives issued by Nepal Rastra Bank.
```

**[passage 2]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.4628)

```
Q: What happens if the loan is overdue?
A: If the total payable amount (loan + interest) is not completely settled on the date of maturity, then amount remaining to be settled shall be considered overdue and will attract Daily Interest and late fees (per 30 late days) after maturity days. Any deposits made in the account after the maturity date will be automatically debited by the system, till the outstanding payable amount is fully settled. In-case of loan being in overdue status for extended period of time, the customer will be subject to bank’s recovery procedures and legal clauses applicable as per NRB regulations.
```

**[passage 3]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.4599)

```
Q: How does settlement of loan happen?
A: On loan maturity date, the principal amount plus applicable interest amount is automatically debited from your account and the loan is settled. You need to maintain the required balance in your account to settle the outstanding payable amount, otherwise the loan will go into overdue status. In case there is insufficient balance in your account than outstanding payable amount on maturity date, then your account shall be debited by all available balance on maturity date and every day thereafter until remaining payable amount is recovered in full. Daily interest amount and late fees will be applicable for late days after maturity date.
```

**[passage 4]** `https://www.nabilbank.com/product/education-loan` — Education Loan in Nepal – Student Loan for Study Costs (score 0.4514)

```
and property release before one year is not allowed except visa rejection case.

Prepayment change will not be applicable in case of visa rejection.

Fees & Charges
Particulars
Charges
Loan Administration Fee
0.75% of the loan amount
Commitment Fee
0.15% of the unutilized limit
Prepayment Fee
Prepayment Time Period
Rate of Prepayment
Within 2 years from the date of
disbursement
0.75% of the prepaid
amount
From 2 to 5 years from the date
of disbursement
0.375% of prepaid amount
After 5 years from the date of
disbursement
0.15% of prepaid amount
For Fixed Interest Rate Loans, Prepayment fee of 0.75% on prepaid amount shall be applicable.
```

**[passage 5]** `https://www.nabilbank.com/product/housing-loan` — Housing Loan in Nepal - Best Home Loan in Nepal (score 0.4496)

```
as applicable with the Banker’s Clause for the full value.

The property proposed for the mortgage should have at least 8 feet wide motorable access.

if the property is 1 ropani or above in area then 10 feet wide motorable access is required.

Fees & Charges
Particulars
Charges
Loan Administration Fee
0.75% of the loan amount
Commitment Fee
0.15% of the unutilized limit in case of construction of building
Prepayment Fee
Prepayment Time Period
Rate of Prepayment
Within 2 years from the date of
disbursement
0.75% of the prepaid
amount
From 2 to 5 years from the date
of disbursement
0.375% of prepaid amount
After 5 years from the date of
disbursement
0.15% of prepaid amount
For Fixed Interest Rate Loans, Prepayment fee of 0.75% on prepaid amount shall be applicable.
```

</details>

**Grade:** `________________`

---

## 9. q37 [fees] — states a figure

**Question:** setup charge on a car loan

**Answer given:**

> The setup charge for a car loan at Nabil Bank is a Loan Administration Fee of 0.75% of the loan amount [https://www.nabilbank.com/product/auto-loan].

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/product/auto-loan` — Auto Loan in Nepal – Car & Vehicle Financing at Low Interest Rates (score 0.5649)

```
Charges Loan Administration Fee 0.75% of the loan amount Commitment Fee 0.15% of the unutilized limit Prepayment Fee Prepayment Time Period Rate of

Prepayment Within 2 years from the date of disbursement 0.75% of the prepaid amount From 2 to 5 years from the date of disbursement 0.375% of prepaid amount After 5 years from the date of disbursement 0.15% of prepaid amount For Fixed Interest Rate Loans, Prepayment fee of 0.75% on prepaid amount shall be applicable.

Note: The above rates are subject to change at the direction of the regulator
CIC Charge
On Actual Basis
All other charges as per directives issued by Nepal Rastra Bank.
```

**[passage 2]** `https://www.nabilbank.com/product/auto-loan` — Auto Loan in Nepal – Car & Vehicle Financing at Low Interest Rates (score 0.5493)

```
seven years from the date of registration or at the time of loan maturity Up to 50% of the value of the vehicle at the time of valuation Commercial

Vehicle-EV Not Applicable Upto 6 years Upto 60% of VAT bill Terms & Conditions Equated Monthly Installment (EMI) of the borrower should not exceed 50% of the borrower’s Gross Income after deducting other loan obligations Disclosed income must be substantiated by the transaction volume of the Bank account along with tax paid receipts Two years experience in the field of commercial transport operation is mandatory (For both registered and unregistered transport operators) Fees & Charges Particulars Charges Loan Administration Fee 0.75% of the loan amount Commitment Fee 0.15% of the unutilized limit Prepayment Fee Prepayment Time Period Rate of
```

**[passage 3]** `https://www.nabilbank.com/product/auto-loan` — Auto Loan in Nepal – Car & Vehicle Financing at Low Interest Rates (score 0.4923)

```
owning a car doesn’t require years of planning and saving.

Just choose the best car for yourself and we will help you in making it your own.

Features Attractive and Competitive Interest Rate Quick loan processing with simplified documentation Flexible loan tenure of up to 7 years Equated Monthly Installment (EMI) based loan Interest is charged on the reduced principal outstanding Personal counseling throughout the process Customized and flexible financial solutions Loan processing from wide range of branch networks Preview of Loan Purpose Loan Amount Loan Tenure Financing Ratio New Vehicle (Private- Fuel ) Up to NPR 8 million Up to 7 Years Up to 60% of VAT Bill New Vehicle (Private - EV) Upto 8 million Upto 7 years Upto 60% of VAT bill New Vehicle (Commercial)-Fuel Based Not
```

**[passage 4]** `https://www.nabilbank.com/product/nabil-dhukka-ghar-karja` — Nabil Dhukka Ghar Karja (score 0.4873)

```
should have at least 8 feet wide motorable access.

if the property is 1 ropani or above in area then 10 feet wide motorable access is required.

Fees & Charges
Particulars
Charges
Loan Administration Fee
0.75% of the loan amount
Commitment Fee
0.15% of the unutilized limit in case of construction of building
Prepayment Fee
Prepayment Time Period
Rate of Prepayment
Within 2 years from the date of
disbursement
0.75% of the prepaid
amount
From 2 to 5 years from the date
of disbursement
0.375% of prepaid amount
After 5 years from the date of
disbursement
0.15% of prepaid amount
For Fixed Interest Rate Loans, Prepayment fee of 0.75% on prepaid amount shall be applicable.
```

**[passage 5]** `https://www.nabilbank.com/product/auto-loan` — Auto Loan in Nepal – Car & Vehicle Financing at Low Interest Rates (score 0.4796)

```
to 7 Years Up to 60% of VAT Bill New Vehicle (Private - EV) Upto 8 million Upto 7 years Upto 60% of VAT bill New Vehicle (Commercial)-Fuel Based Not

Applicable Up to 6 Years Up to 70% of VAT Bill and land and/or building with minimum 50% Distress Value covering the loan size Used Vehicle (Private) Up to NPR 8 million 6 years but the age of the vehicle should not exceed a maximum of seven years at the time of loan maturity Up to 50% of the value of the vehicle at the time of valuation Refinance (Terminating Line) Up to NPR 8 million Remaining tenure with BFIs st the time of takeover but age of the vehicle should not exceed a maximum of seven years from the date of registration or at the time of loan maturity Up to 50% of the value of the vehicle at the time of valuation Commercial
```

</details>

**Grade:** `________________`

---

## 10. q09 [documents]

**Question:** what id do i need to bring to start a new acc

**Answer given:**

> To start a new account, you need to provide identification and other documentation as specified. For general account opening, you need to bring a citizenship/passport or foreign passport, a photograph, and a signature specimen. Government regulations require verifying your identity, so these documents are used to assist in that process. [https://www.nabilbank.com/faqs] [https://www.nabilbank.com/faqs]

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/faqs` — FAQ: Account Opening (score 0.4834)

```
Q: Why is this information and documentation required?
A: Government regulations require that we verify your identity before opening an account. We use the information you provide to assist us confirming your identity
```

**[passage 2]** `https://www.nabilbank.com/faqs` — FAQ: Account Opening (score 0.4767)

```
Q: What do I need to open an account online?
A: Nepalese Resident Foreign Nationals KYC/AML form KYC/AML form PP size Photograph PP size Photograph Citizenship/Passport Passport Birth Certificate – For Minor Birth Certificate – For Minor who doesn’t have passport FCY income source – for FCY account Valid Visa Location Map Reference from Embassy/ Employer/Institution (Foreign Nationals) Signature Specimen Location Map Signature Specimen
```

**[passage 3]** `https://www.nabilbank.com/service/corporatepay` — CorporatePAY (score 0.4466)

```
Cash Credit Account & Vendor Account Enrollment
corporatePAY Activation Manual
FAQs
Required Documents [With Fund Transfer Facility]
1.

(For Public Ltd., Pvt Ltd., BFIs, Schools & College etc.)
Board Resolution to avail corporateP
AY
OR
(For INGOs, Diplomat Missions, Embassies, Development Org., Gov & Semi Gov Org and Proprietorship etc.)
Authority Letter to avail corporate
AY
2.

corporatePay and NPI Terms & Conditio
Required Documents [For View Purpose Only]
1.
```

**[passage 4]** `https://www.nabilbank.com/faqs` — FAQ: Account Opening (score 0.4444)

```
Q: When will my new account be activated?
A: As soon as you submit all the required documents {point no. 12} your account will be activated which will be duly notified by our Online Account Team.
```

**[passage 5]** `https://www.nabilbank.com/faqs` — FAQ: Deposits (score 0.4284)

```
Q: What are the documents required to open Nabil Gen-N account?
A: i. Application form ii. PP size Photograph iii. Citizenship/Passport iv. Location Map v. Signature Specimen
```

</details>

**Grade:** `________________`

---

## 11. q18 [eligibility]

**Question:** am i qualified for foneloan how to check

**Answer given:**

> To check if you are eligible for Nabil FoneLoan, you need to log in to your NabilSmartBank (mobile banking application). If you are eligible, the FoneLoan icon will be visible on your mobile banking application's landing page. Clicking on this icon will allow you to register for the service and proceed with applying for Nabil FoneLoan. [https://www.nabilbank.com/faqs]

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.5532)

```
Q: How will I know if I am eligible for Nabil FoneLoan?
A: First you need to log in to your NabilSmartBank (mobile banking application). In case you are eligible for Nabil FoneLoan service, FoneLoan icon will be visible on the landing page of your mobile banking application as shown in the picture below: Then you can click on the FoneLoan icon, register for Nabil FoneLoan Service and go ahead with applying for Nabil FoneLoan. Nabil SmartBank users who are not within the scope or are ineligible for Nabil FoneLoan will not have the FoneLoan Icon displayed on their app.
```

**[passage 2]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.4907)

```
Q: Do I need to present my source of income or salary certificate to avail Nabil FoneLoan Service?
A: No. For Nabil FoneLoan, credit assessment of your account is done by Decision Analytics software, which studies the transaction history of your salary account. Hence, an additional document for source of income like salary certificate is not required.
```

**[passage 3]** `https://www.nabilbank.com/faqs` — FAQ: Login (score 0.4543)

```
Q: What is Verified by VisaTM?
A: https://nabilacs.compassplus.com/enrollment/index.jsp
```

**[passage 4]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.4492)

```
Q: What happens if I have to leave the company I am working with and have Nabil FoneLoan outstanding in my name?
A: You will have to settle the due amount for any FoneLoan you may avail. Once you leave the company you are working with you will be ineligible to avail FoneLoan unless you join any other company and have salary account in Nabil (subject to eligibility performed from analytics software).
```

**[passage 5]** `https://www.nabilbank.com/content/result` — Result (score 0.4257)

```
(6) months, based on the Bank's requirements.

The Bank reserves the right to call any number of candidates, or none, from the waiting list.

S.N.

Written Test ID
Candidate's Name
Bank-MT-51154
Krittika Gorkhali
Bank-MT-51527
Prekshya Rawal
Bank-MT-51177
Bimal Kumar Mehta
Bank-MT-51181
Dipa Pun
Bank-MT-51021
Pramesh Thapa Magar
Following the vacancy announcement for the position of Trainee Assistant published in Arthik Abhiyan Daily on 19 April 2026 through Merojob on behalf of the Bank and upon completion of the written examination and interview process, following candidates have been selected for the position of
Trainee Assistant.

List of Selected Candidates
S.N.
```

</details>

**Grade:** `________________`

---

## 12. q13 [features]

**Question:** what things can i do on the smartbank app

**Answer given:**

> With Nabil SmartBank application, you can access and manage your Nabil Bank account/cards to perform the following services: Easy Access of your Account Information, Scan and Pay using your QR or share your QR to receive payments, Intra & Inter Bank Fund Transfer, Top-up Facility, Merchant Payment, Utility Bill Payments, Biometrics Login, and Forgot Password. [https://www.nabilbank.com/faqs]

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.5497)

```
Q: What are the Key Features of Nabil SmartBank?
A: With Nabil SmartBank application, you can access and manage your Nabil Bank account/cards to perform the following services: Easy Access of your Account Information (Be it Current, Savings or Fixed Deposit Accounts) Scan and Pay using your QR or share your QR to receive payments. Intra & Inter Bank Fund Transfer Top-up Facility: NTC Prepaid, Postpaid, ADSL, CDMA, Landline, Ncell Prepaid, SmartCell, Dish Home and Sim TV accounts. Merchant Payment: Electricity, Internet, TV, Insurance, Khanepani, Domestic Airlines, Bus Ticket, Capitals, Movies, Travels & Tours, Events, Education Fees. Utility Bill Payments: Credit Card Bill Payments, NT & Ncell Postpaid, Recharge Card of NTC, Ncell & SmartCell Easy Access of your Card with functionalities of transaction history, deactivation/activation Biometrics Login. Use your fingerprint/Face Recognition to login and make payments. Forgot Password: If you forget the password of the Nabil SmartBank account, you can easily reset the password and Pin from Forgot Password Option. ATMs and branches location with its route navigation. Access to latest foreign exchange rates issued by the bank and stock market value of the bank. Note: Your mobile service provider may apply data charges and Nabil Bank is not responsible for same
```

**[passage 2]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.5470)

```
Q: What is Nabil SmartBank?
A: Nabil SmartBank is Nabil's Official Mobile Banking App. It allows you an easy banking from your hand held devices, from anywhere anytime with wide range of features.
```

**[passage 3]** `https://www.nabilbank.com/individual` — Personal Banking Services | Accounts, Loans & More - For Individuals (score 0.5222)

```
Savings
Our esteemed shareholders have earned the right to demand the absolute best from us and it is our duty to meet those expectations.

Learn More
Apply Now
Auto Loan
Auto Loan
Cars have become our necessity as the developing times have made us more mobile and there is nothing that surpasses the comfort and security of traveling in your own car.

Learn More
Calculator
Smart Fixed Deposit
Smart Fixed Deposit
A smart & easy way to earn more with an attractive interest rate...

Learn More
Our Stories
Our contribution
towards the community
Read Our Stories
Bank from
everywhere
Mobile
Internet
Our Branches
ATM
Change the way you bank, with nBank
Send to Mobile Number
More Info
```

**[passage 4]** `https://www.nabilbank.com/product/-nabilnet-internet-banking` — NabilNet Internet Banking (score 0.4973)

```
mentioned below Click on “Generate Activation Code” The system will deliver the activation code to your registered Email ID and Mobile Number Click

on “Download MobiToken App” and input 5 digits activation code received in your Email ID and Mobile Number Select your “Device Type” (J2ME, BlackBerry & Android) you want to install the app on Click on “Submit” Create your “MPIN” & Re-enter it Click on “Submit” and it will navigate you (User) to download application Click on “Download and Acknowledge Button” Click on “Ok” to download application in the desired location Once downloaded, you can install the same in your mobile too Mobitoken User Manaul Click here to download NABIL 2FA MobiToken User Manual Secured Banking Tips At Nabil Bank, it is our continuous endeavor to make you aware of
```

**[passage 5]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.4960)

```
Q: Do I need to be a mobile banking customer to be able to use Nabil FoneLoan?
A: Yes. As Nabil FoneLoan is executed and delivered through mobile banking, you need to be registered for Nabil Bank’s mobile banking service and have Nabil Smart Bank application installed in your mobile phone. If you have a bank account but not registered for mobile banking service, then you will have to download the Nabil Bank’s mobile banking application “Nabil SmartBank” from Google Play Store or Apple App Store and self -register. You can also go to http://onelink.to/cxt9hv for download of the app. Then for Nabil FoneLoan service, you can simply click the FoneLoan icon displayed on the landing page of your mobile banking application and register by providing your email address and other details.
```

</details>

**Grade:** `________________`

---

## 13. q14 [process]

**Question:** how to set up banking on viber

**Answer given:**

> To set up banking on Viber, you need to start by subscribing to Nabil Bank’s Public Account within the Viber app. Once subscribed, you can start a conversation with the bank by sending a 'Hi' or 'Hello' message. This will bring up the interactive menus, allowing you to use various banking services through Viber Banking. If you haven't already registered for Mobile Banking, you will need to do so first as you cannot register for Viber Banking without it. [https://www.nabilbank.com/faqs] [https://www.nabilbank.com/faqs]

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.8556)

```
Q: How do I use ViberBanking?
A: You will need to simply start a conversation with the bank’s Public Account to use the various services in Viber Banking? Start a one-on-one conversation with the Bank by sending a ‘Hi’ or ‘Hello’ message to the bank. You will promptly receive a response and the interactive menus will become available to you. Tap the corresponding menu buttons at the bottom to use Viber Banking.
```

**[passage 2]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.7990)

```
Q: How do I get started using ViberBanking?
A: Start up the Viber app in your device and go to Public Accounts by tapping the icon. Tap the icon to search for the Bank’s Public Account by entering ‘Nabil Bank’ in the given space. The public account for the bank will be displayed. Tap the icon to subscribe to Nabil Bank’s public account. Once subscribed, the corresponding icon will change to icon and you will receive a welcome notification in-app.
```

**[passage 3]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.7931)

```
Q: How do I install ViberBanking?
A: You do not need to install Viber Banking separately, as it will be available in your Viber app. However, you may need to install the Viber app if not already installed on your device. You need to simply start up your regular Viber app and subscribe to our bank’s Public Account within the app to use the services.
```

**[passage 4]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.7884)

```
Q: How do I register for ViberBanking?
A: Select the Nabl Bank’s Public Account and start a conversation by tapping the icon. Next, send a ‘Hi’ or ‘Hello’ message to the bank through the chat interface to bring up the scrollable menu items. Tap the Register button to send the registration request to the bank. Enter your registered mobile number and send it when prompted. You will receive a 6-digit registration token as SMS to your mobile number. Send your 6-digit token when prompted. The bank will send you a message confirming that you were successfully registered. You will now be able to use the account related services through Viber Banking.
```

**[passage 5]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.7315)

```
Q: Why cannot I register for ViberBanking?
A: You will have to be already subscribed to our Mobile Banking Service before you can register for Viber Banking. Please make sure you are registered with the same mobile number that you intend to use with Viber. You can always get in touch with us and register for Mobile Banking if you haven’t already done so.
```

</details>

**Grade:** `________________`

---

## 14. q11 [documents]

**Question:** what do i need to bring for a gen n acount

**Answer given:**

> To open a Nabil Gen-N account, you need to bring the following documents:
> - Application form
> - PP size Photograph
> - Citizenship/Passport
> - Location Map
> - Signature Specimen
> 
> [https://www.nabilbank.com/faqs]

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/faqs` — FAQ: Deposits (score 0.4657)

```
Q: What are the documents required to open Nabil Gen-N account?
A: i. Application form ii. PP size Photograph iii. Citizenship/Passport iv. Location Map v. Signature Specimen
```

**[passage 2]** `https://www.nabilbank.com/faqs` — FAQ: Deposits (score 0.3940)

```
Q: How can I apply for a Nabil Gen-N Account?
A: You can apply for this account online or by visiting the nearest branch. Click here to open your account online now.
```

**[passage 3]** `https://www.nabilbank.com/faqs` — FAQ: Merchant Acquiring (score 0.3486)

```
Q: What are the documents required to enroll into Nabil EPG merchantship?
A: Below are the checklists as per registration type Particular Company Proprietorship/Partnership PAN Certificate ✔ ✔ Registration Certificate ✔ ✔ Citizenship Certificate ✔ ✔ PP Size photo ✔ ✔ Memorandum of Association ✔ Article of Association ✔ Board Minute ✔
```

**[passage 4]** `https://www.nabilbank.com/product/nabil-gen-n-account` — Nabil Gen-N Savings Account (score 0.3376)

```
Nabil Gen-N Account
Nabil Gen-N is a digital savings deposit scheme designed for today’s generation.

This account is a perfect reflection of the New Generation's lifestyle who value the ease of banking and the speed of transactions to a greater extent.
```

**[passage 5]** `https://www.nabilbank.com/faqs` — FAQ: Merchant Acquiring (score 0.3370)

```
Q: What are the documents required to enroll into Nabil POS merchantship?
A: Below are the checklists as per registration type Particular Company Proprietorship/Partnership PAN Certificate ✔ ✔ Registration Certificate ✔ ✔ Citizenship Certificate ✔ ✔ PP Size photo ✔ ✔ Memorandum of Association ✔ Article of Association ✔ Board Minute ✔
```

</details>

**Grade:** `________________`

---

## 15. q19 [eligibility]

**Question:** is any security needed for foneloan

**Answer given:**

> No security or collateral is needed for Nabil FoneLoan. The loan is based on an analytical study of your banking transactions [https://www.nabilbank.com/faqs].

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.5100)

```
Q: Do I need to pledge a collateral at the bank to avail Nabil FoneLoan service?
A: No. Nabil FoneLoan is a collateral free loan.
```

**[passage 2]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.4540)

```
Q: Do I need to submit any document to avail Nabil FoneLoan Service?
A: No. If you already have a bank account in Nabil Bank, then you will not have to submit any additional document to avail Nabil FoneLoan Service. It’s a paper free lending service. However, if you don’t have a bank account in Nabil Bank or have dormant account, you will have to submit necessary documents to Bank for the same.
```

**[passage 3]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.4404)

```
Q: Do I need to present my source of income or salary certificate to avail Nabil FoneLoan Service?
A: No. For Nabil FoneLoan, credit assessment of your account is done by Decision Analytics software, which studies the transaction history of your salary account. Hence, an additional document for source of income like salary certificate is not required.
```

**[passage 4]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.4375)

```
Q: What happens if I have to leave the company I am working with and have Nabil FoneLoan outstanding in my name?
A: You will have to settle the due amount for any FoneLoan you may avail. Once you leave the company you are working with you will be ineligible to avail FoneLoan unless you join any other company and have salary account in Nabil (subject to eligibility performed from analytics software).
```

**[passage 5]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.4361)

```
Q: What are the major benefits of Nabil FoneLoan to customer?
A: Contact Less Digital Lending Experience: Entire lending process happens through mobile banking; No bank visit, No paper work, no hassle of conventional credit application process. Instant (pre-approved) Loan: All process of loan application, approval and disbursement done instantly at real time, within few minutes. Collateral Free Loan: Lending based on analytical study of customer’s banking transactions, no collateral required. Micro Loans: Can apply even for small loan amounts, up to 1 lakh.
```

</details>

**Grade:** `________________`

---

## 16. q15 [process] — **added**, states a figure

**Question:** steps to confirm my own acount in the app

**Answer given:**

> To self-verify your account, follow these steps:
> 1. Go to the "Bank Account > Manage Account" section in the app.
> 2. Click on the pending bank account in the list and select the "Self-Verify Account" option.
> 3. Follow the automated process, which includes receiving an OTP on your verified mobile number and email address.
> 4. Verify the micro-deposits sent to your account.
> Once verified, your account will be activated for normal transactions. [https://www.nabilbank.com/faqs]

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/service/corporate-nbank` — Corporate nBank App & Web for Organizations and Firms (score 0.4268)

```
App & Web registration.

Other Organizations:
Corporate nBank Application Form
signed by the authorized signatory with the organization’s stamp.

Board Minute
to avail the corporate nBank App & Web, mentioning the mobile number and email address for nBank App & Web registration.

Request Letter Form
signed by authorized signatory with the organization's stamp.
```

**[passage 2]** `https://www.nabilbank.com/faqs` — FAQ: Account Opening (score 0.4124)

```
Q: Why is this information and documentation required?
A: Government regulations require that we verify your identity before opening an account. We use the information you provide to assist us confirming your identity
```

**[passage 3]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.4097)

```
Q: How do I self-verify my account?
A: To verify account, follow the mentioned procedures Step 1: Go to link bank account under Bank Account > Manage Account to link your account. Step 2: In pending bank accounts list, click on the pending bank account and go option of self-verify account. Step 3: Based on the input information and automated process for self-verification, an OTP will be sent to the verified mobile number and email address that is registered at Nabil. Step 4: After the successful verification of One Time Password, the status of the linked account will change as ‘AUTOACCEPTAPPROVAL’. Step 5: The system will then generate two micro-deposit amounts that will be credited on the customer’s linked bank account. Step 6: You will now have to check your account and input the two micro-deposit amounts. Once both micro-deposit amounts are verified, the linked account will be verified automatically and the status of the account will change as ‘ACCEPTED.’ Step 7: Now the linked Nabil account can be used for normal transaction up to the specified transaction limit.
```

**[passage 4]** `https://www.nabilbank.com/faqs` — FAQ: Account Opening (score 0.4059)

```
Q: When will my new account be activated?
A: As soon as you submit all the required documents {point no. 12} your account will be activated which will be duly notified by our Online Account Team.
```

**[passage 5]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.4013)

```
Q: How will I know if I am eligible for Nabil FoneLoan?
A: First you need to log in to your NabilSmartBank (mobile banking application). In case you are eligible for Nabil FoneLoan service, FoneLoan icon will be visible on the landing page of your mobile banking application as shown in the picture below: Then you can click on the FoneLoan icon, register for Nabil FoneLoan Service and go ahead with applying for Nabil FoneLoan. Nabil SmartBank users who are not within the scope or are ineligible for Nabil FoneLoan will not have the FoneLoan Icon displayed on their app.
```

</details>

**Grade:** `________________`

---

## 17. q17 [features] — **added**, states a figure

**Question:** how much can foneloan give me and for how many months

**Answer given:**

> Nabil FoneLoan provides a loan amount up to NPR 1, 00,000 and a loan tenure ranging from 1 day to 30 days. [https://www.nabilbank.com/faqs]

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.5485)

```
Q: What is the range for loan amount and loan tenure of Nabil FoneLoan?
A: Currently, the applicable range for loan amount is up to NPR 1, 00,000/- and applicable range for loan tenure is 1 day to 30 days.
```

**[passage 2]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.4253)

```
Q: Is prepayment of the loan allowed?
A: No. Currently the loan tenure for Nabil FoneLoan is limited to maximum of just 30 days, hence the prepayment of loan before the maturity date, set by the customer, is not allowed.
```

**[passage 3]** `https://www.nabilbank.com/service/nabil-foneloan` — Nabil FoneLoan (score 0.3904)

```
Nabil FoneLoan
An innovative digital lending service that provides small short-term pre-approved loans instantly through the nBank app.

So, why wait to enjoy what you want when you can have it with Nabil Fone Loan
Benefits to Customer
Contact-less Digital Lending Experience
: Entire lending process happens through mobile banking; No bank visit, No paperwork, no hassle of conventional credit application process.

Instant (pre-approved) Loan
: All process of a loan application, approval and disbursement done instantly at real time, within few minutes.

Collateral Free Loan
: Lending based on analytical study of customer’s banking transactions, no collateral required.

Micro Loans
: Can apply even for small loan amounts up to NPR 2 lakh.
```

**[passage 4]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.3781)

```
Q: What are the charges involved in availing Nabil FoneLoan Service?
A: To avail Nabil FoneLoan Service, customer will have to pay following charges to the bank: Processing fee Interest on principal till Maturity Date Daily Interest on Remaining Payable after Maturity Date till loan is settled in full Late fee charges in case of loan being overdue
```

**[passage 5]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.3609)

```
Q: What happens if I have to leave the company I am working with and have Nabil FoneLoan outstanding in my name?
A: You will have to settle the due amount for any FoneLoan you may avail. Once you leave the company you are working with you will be ineligible to avail FoneLoan unless you join any other company and have salary account in Nabil (subject to eligibility performed from analytics software).
```

</details>

**Grade:** `________________`

---

## 18. q35 [process] — **added**, states a figure

**Question:** customer says payment went wrong how is it sorted out

**Answer given:**

> If a payment goes wrong, the customer should follow the procedure for paying to merchants as described [passage 3]. If the issue persists, the customer can contact Nabil Bank's customer care at 01-5970015 or through email at customercare@nabilbank.com for further assistance. [passage 5]

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/faqs` — FAQ: Merchant Acquiring (score 0.5076)

```
Q: If for multiple reasons, like connectivity issue or application error, alert is not delivered to the merchant, how shall merchant confirm the payment?
A: Generally, such connectivity issues are rare, however, if such an issue arises the merchant can directly contact bank to confirm the transaction.
```

**[passage 2]** `https://www.nabilbank.com/faqs` — FAQ: Merchant Acquiring (score 0.4985)

```
Q: In case there are any transaction disputes what is the procedure to be followed?
A: The customer/merchant can inform/write to bank at card.dispute@nabilbank.com for handling of dispute. Bank shall analyze the issue in order to resolve.
```

**[passage 3]** `https://www.nabilbank.com/faqs` — FAQ: Merchant Acquiring (score 0.4606)

```
Q: What is the procedure for customers to pay to the merchants?
A: Visit the respective website Customer chooses their desired product/service Customer is re-directed into Nabil’s secure page for payment Customer inputs card details into the page OTP code is sent to customer’s registered mobile and email address to confirm the transaction After successful OTP is entered, the payment is successful
```

**[passage 4]** `https://www.nabilbank.com/service/pos` — POS (score 0.4578)

```
their request to branch or write to card@nabilbank.com.

The request must include necessary details and should come from their registered email.

Following are the cards acceped:
Visa
Mastercard
Unionpay
SCT
If in case the merchant does not get the merchant transaction slip, this itself can be assumed as failed transaction.

In such case the transaction has to be re-done.

Below are the checklists as per registration type Particular
Company
Proprietorship/Partnership
PAN Certificate
Registration Certificate
Citizenship Certificate
PP Size photo
Memorandum of Association
Article of Association
Board Minute
It can generally take 7 - 30 working days for the dispute to be resolved, however, it also depends on details, supporting document/evidence bank receive from merchant/customer.

View More
```

**[passage 5]** `https://www.nabilbank.com/faqs` — FAQ: Merchant Acquiring (score 0.4168)

```
Q: Where should merchant contact, if they experience some issues (be it operational or technical)?
A: Merchant can reach out to branch or contact customer care: 01-5970015. They can also correspond through email: card@nabilbank.com or customercare@nabilbank.com .
```

</details>

**Grade:** `________________`

---

## 19. q40 [process] — **added**, states a figure

**Question:** what time do branches shut on weekdays

**Answer given:**

> On weekdays, branches of Nabil Bank normally shut at 4:00 PM. However, some branches have extended hours until 5:30 PM on weekdays. For specific branch hours, you can refer to the business hours provided on the Nabil Bank website or contact the bank directly. [https://www.nabilbank.com/content/business-hours]

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/content/business-hours` — Business Hours (score 0.4911)

```
Normal Business/Transaction Hours Monday to Friday 09:00 AM to 4:00 PM Extended Banking/ Holiday Counter Business Hour Holiday Counter Banking Service Hours as per NRB Provision # Province Branch Transaction Hours Koshi Dharan,Itahari, Damak, Birtamod 09:00 AM to 01:00 PM Madesh Janakpur (Pidarichowk) Bagmati Hetauda, NewRoad, Bijulibazar, Maharajgunj, Kaushaltar, Narayangadh Lumbini Bhairahawa, Ghorahi Karnali Surkhet 365 Days Counter ## Province Branch Transaction Hours Koshi Biratnagar All branches except Teendhara 09:00 AM to 01:00 PM Teendhara Branch 01:00 PM to 04:00 PM Madesh Birgunj Bagmati Teendhara,Lalitpur Gandaki Pokhara Lumbini
```

**[passage 2]** `https://www.nabilbank.com/faqs` — FAQ: Payments for Convera (score 0.4046)

```
Q: When will the payment amount be sent to Convera?
A: If customers visit the branch, provide all the documents, deposits the amount and completes the process within 4:00 PM from Sunday to Thursday and 1:00 PM on Friday, such payments shall be sent on the same day. Other requests on working days received after the cut off time mentioned above shall be processed on the next working day to Convera. No transaction shall be done on holidays but customers can still send money to Convera’s NPR account through RTGS or IPS.
```

**[passage 3]** `https://www.nabilbank.com/content/business-hours` — Business Hours (score 0.3803)

```
except Teendhara 09:00 AM to 01:00 PM Teendhara Branch 01:00 PM to 04:00 PM Madesh Birgunj Bagmati Teendhara,Lalitpur Gandaki Pokhara Lumbini

Butwal, Nepalgunj (Dhambojhi Chowk) Sudur Paschim Dhangadi Evening Counter/Extended Banking Service Hours Province Branch Transaction Hours Koshi Biratnagar, Birtamode(BNC) 04:30 PM to 05:30 PM (Monday to Friday) Madesh Birgunj Bagmati Teendhara, Lalitpur Gandaki Pokhara Lumbini Butwal Sudur Paschim Dhangadi Karnali Surkhet Cash Deposit up to Rs.

1 Million and Cash Withdrawal up to Rs.

200K  will be provided from 365 days, holidays and extended Banking service hours
Services available form holiday counter Branches:ECC.
```

**[passage 4]** `https://www.nabilbank.com/content/business-hours` — Business Hours (score 0.2772)

```
up to Rs.

200K  will be provided from 365 days, holidays and extended Banking service hours
Services available form holiday counter Branches:ECC.

IPS,RTGS & Remittance (FCY exchange)
#  Holiday banking Services will be provided on specific holidays as provisioned by NRB &  other declared Public Holidays by Nepal Government
## Branches providing 365 days’ counter will also provide all services as prescribed by NRB during specific Public Holiday & other declared holidays by Nepal Government.
```

**[passage 5]** `https://www.nabilbank.com/product/payments-for-convera` — Payments for Convera (score 0.2636)

```
the same day.

Other requests on working days received after the cut off time mentioned above shall be processed on the next working day to Convera.

No transaction shall be done on holidays but customers can still send money to Convera’s NPR account through RTGS or IPS.

The process of final settlement to the university shall be done by Convera itself and it takes them a maximum of 72 hours (maximum filter) to update the dashboard after payment is made.

Customers can also find the information regarding the settlement time in the Payment Instruction quote.

At first the customers book the payment from convera and then generate payment instruction quote.

After receiving payment instruction quote which is valid for 72 hours from the date of booking.
```

</details>

**Grade:** `________________`

---

## 20. q43 [features] — **added**, states a figure

**Question:** how fast do i get cash against gold

**Answer given:**

> You can receive funds within 1 hour of loan approval with Nabil Instant Gold Loan. [https://www.nabilbank.com/product/nabil-instant-gold-loan]

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/product/nabil-instant-gold-loan` — Gold Loan in Nepal - Instant Loan Against Gold in 1 Hour (score 0.5000)

```
Nabil Instant Gold Loan
Nabil Instant Gold Loan provides the customer with a quick and reliable financing solution, allowing them to leverage the value of their gold assets with ease.

The customer can receive funds within 1 hour of loan approval.

The loan is offered at highly competitive rates, making it an affordable option for managing immediate financial needs.

The process is straightforward, requiring minimal paperwork.
```

**[passage 2]** `https://www.nabilbank.com/calculator` — Calculator (score 0.4667)

```
be returned upon full repayment of the loan.

Enjoy flexible repayment options with loan amounts up to NPR 1 million and tenures of up to 10 years.

Learn More
Nabil Instant Gold Loan
Nabil Instant Gold Loan
is a financing solution that allows customers to leverage the gold to manage immediate financial needs.

Learn More
Nabil Dhukka Ghar Karja
Nabil Dhukka Ghar Karja provides you with the benefit of a fixed interest rate, eliminating concerns about fluctuating rates and EMIs.

This unique facility is designed to swiftly and seamlessly fulfill your dream of homeownership.

Learn More
Calculator
```

**[passage 3]** `https://www.nabilbank.com/product/nabil-instant-gold-loan` — Gold Loan in Nepal - Instant Loan Against Gold in 1 Hour (score 0.4629)

```
rates, making it an affordable option for managing immediate financial needs.

The process is straightforward, requiring minimal paperwork.

Available Branches
Inside Valley: Kumaripati, Kalimati, Suryabinayak, Mangalbazar, New Road, Koteshwor, Naya Bazaar
Outside Valley: Chipledhunga, Phidim, Butwal-Yogikuti, Nepalgunj-Bhanubhakta Chowk, Dharan-Bargachhi, Hetauda, Birgunj, Narayangadh-Milanroad, Biratnagar, Janakpur-Pidarichowk, Ratopool Dhangadhi, Ghorahi
Features of Nabil Gold Loan
Competitive Interest rate
Up to 70% Financing of FMV
Free Insurance
Disbursement within 1 hour
Required Documents
Citizenship Copy of applicant and nominee
Photo of applicant and nominee
Invoice mandatorily required in case of loan amount of more than Rs.

1 million
Gold to be pledged as collateral
```

**[passage 4]** `https://www.nabilbank.com/nabilbank/products/individual-loans` — Individual Loans (score 0.4410)

```
the gold you desire while paying in affordable EMIs.

The purchased gold is held as collateral and will be returned upon full repayment of the loan.

Enjoy flexible repayment options with loan amounts up to NPR 1 million and tenures of up to 10 years.

Learn More
Quick View
Learn More
Quick View
Nabil Affordable Housing Loan
Interest Rate
5.33
Affordable Housing Loan Scheme is
a new initiative designed to make home ownership more accessible to all ndividuals and families
Learn More
Quick View
Learn More
Quick View
Nabil Sahayatri Karja
Loyalty financing
Learn More
Quick View
Learn More
Quick View
Nabil Instant Gold Loan
Nabil Instant Gold Loan
is a financing solution that allows customers to leverage the gold to manage immediate financial needs.
```

**[passage 5]** `https://www.nabilbank.com/product/nabil-dhukka-sun-kharid-karja` — Loan to Buy Gold in Nepal - Nabil Dhukka Sun Kharid Karja (score 0.4385)

```
Nabil Dhukka Sun Kharid Karja
Nabil Dhukka Sun Kharid Karja
is a convenient gold loan facility designed to help you purchase gold jewelry through Nabil Bank’s network of registered jeweler merchants.

With financing of up to 70% of the jewelry’s fair market value, you can own the gold you desire while paying in affordable EMIs.

The purchased gold is held as collateral and will be returned upon full repayment of the loan.

Enjoy flexible repayment options with loan amounts up to NPR 1 million and tenures of up to 10 years.
```

</details>

**Grade:** `________________`

---

## 21. q42 [process] — **added**, states a figure

**Question:** forgot my card pin how to make a new one at the atm

**Answer given:**

> To generate a new PIN at an ATM, follow these steps:
> 1. Insert your Nabil Card into the ATM.
> 2. Select your preferred language.
> 3. Use the "Generate OTP for PIN" option.
> 4. Receive the OTP on your registered mobile number and re-insert your card.
> 5. Re-select your preferred language.
> 6. Enter the OTP in the "Enter OTP to change your PIN" option.
> 7. Set/Reset the desired PIN and confirm.
> 8. Remove the card after the PIN change is successful.
> 
> For detailed steps, refer to [https://www.nabilbank.com/service/green-pin].

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/service/green-pin` — Green PIN (score 0.5965)

```
for Nabil Green PIN Generation
The process is applicable for new PIN generation after a new Nabil Card is received or for resetting the existing PIN.

Step 1  -   Insert the card in NABIL Bank ATM
Step 2  -   Select your preferred language
Step 3  -   Use “Generate OTP for PIN” option
Step 4  -   Subsequently, the ATM pushes back your ATM card
Step 5  -   Receive OTP in your registered mobile number and then re-enter your card into the ATM
Step 6  -   Re-select your preferred language
Step 7  -   Enter the OTP in “Enter OTP to change your PIN” option
Step 8  -   Set/Reset the desired PIN and confirm
Step 9  -   Remove the Card after PIN change success
```

**[passage 2]** `https://www.nabilbank.com/service/green-pin` — Green PIN (score 0.5052)

```
Green PIN
Nabil Green PIN, is an instant, secured, and paperless method of generating/regenerating Personal Identification Number (PIN) for cardholders through a wide NABIL ATM network.

This is a modern and seamless way to generate a new PIN or reset PIN without a bank counter visit.

This Self-Service functionality eliminates the need for tamper-proof envelopes and other paper documentation offering an eco-friendly solution.

The digital initiative by Nabil Bank is not only convenient but contributes to environmental protection
Process for Nabil Green PIN Generation
The process is applicable for new PIN generation after a new Nabil Card is received or for resetting the existing PIN.
```

**[passage 3]** `https://www.nabilbank.com/service/nabil-visa--domestic-prepaid-card` — Nabil Visa - Domestic Prepaid Card (score 0.4243)

```
that doesn’t require PIN verification for the transaction **
Real-Time
Card Deactivation/Activation & transaction history through Nabil SmartBank.

Transaction Alerts
with instant SMS and email.

Validity
4 Years
Eco-Friendly Green PIN
, Paperless PIN Generation through Nabil ATM
Terms & Conditions
In these terms and conditions
"The Bank" means Nabil Bank Limited acting through its branches/units and includes its representatives, assigns, successors and/or agents.

"Card" or " Prepaid Card" means applicable prepaid card issued by Nabil Bank to a card member and includes replacement cards.
```

**[passage 4]** `https://www.nabilbank.com/faqs` — FAQ: Merchant Acquiring (score 0.4111)

```
Q: If merchant wish to change their registered number or device, what shall they do?
A: The merchant can submit their request to branch or write to card@nabilbank .com. The request must include email address and should come from their registered email.
```

**[passage 5]** `https://www.nabilbank.com/service/nabil-smart-debit-card` — Nabil Visa Debit Card in Nepal - Domestic Debit Card (score 0.4062)

```
secured online transaction.

Nabil Bank issues Debit card in two scheme viz.

Visa and MasterCard and customers can avail the cards of their choice.

Key Features
Accessibility:
Valid In Nepal, India & Bhutan
Validity: Visa Card for 4 years and Mastercard for 5 years
Widely accepted in ATM, POS & Online
Technology:
Eco-Friendly Green PIN, Paperless PIN Generation through Nabil ATM
Easy Tap & Pay contactless technology that doesn’t require PIN verification for the transaction*
Real-time access to card transaction, status, pin refresh with Nabil SmartBank
Security:
Enhanced Security while shopping online with on the go e-secure Digital security system.

Secure Chip card with Primary method of PIN verification for ATM & POS.
```

</details>

**Grade:** `________________`

---

## 22. q25 [eligibility] — **added**, states a figure

**Question:** im not nepali can i still bank with nabil

**Answer given:**

> The passages do not specify eligibility for non-Nepalese citizens to open accounts at Nabil Bank. The FAQ mentions that Nabil Gen-N Account is for Nepalese citizens 18 years and above, but it does not cover other account types. Therefore, it is unclear from the provided information whether non-Nepalese citizens can bank with Nabil. You may need to contact Nabil Bank directly for specific eligibility rules for non-Nepalese customers. [https://www.nabilbank.com/faqs]

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/product/current-account-individual` — Current Bank Accounts & Deposits in Nepal for Individuals (score 0.7312)

```
have to follow either of the procedures mentioned below:
Visit your nearest Nabil Bank branch and contact Customer Service Department representative.

Download application form -
Account Opening Form (Individual)
.

After you download the form, follow these steps:
Print and complete the application form.

Submit the form and the required documents at any of our brances.

Investment services through Nabil Invest
With the mission to be 1st Choice Provider of Complete Financial Solutions, we have ventured into capital market related activities and incepted a subsidiary- NABIL INVESTMENT BANKING LTD (NABIL INVEST) along with CG FINCO P LTD as the institutional shareholder to render investment banking related services.
```

**[passage 2]** `https://www.nabilbank.com/product/nabil-jestha-bachat-khata` — Nabil Jestha Bachat Khata - Sr Citizen Saving Scheme in Nepal (score 0.7189)

```
Nabil Jestha Bachat Khata
Your Golden Age opens up whole new golden opportunities to explore and venture into.

Nabil Jestha Bachat allows you to enjoy this new phase of life with a host of facilities and special privileges.

Interest Rate
Minimum Deposit:
Nil
Interest Rate
2.75
Features
Account Statement
Cheque Book Issuance
Balance Certificate
nBank (Mobile Banking): Free for first year
nBank Web (Internet Banking): Free
Swift Transfer/Demand Draft: 50% discount
Locker Facility: Available
How to Apply
To open a Nabil Jestha Bachat account, you just have to follow either of the procedures mentioned below:
Visit your nearest Nabil Bank branch and contact the Customer Service representative
You can also download an application form (
Account Opening Form (individuals)
).
```

**[passage 3]** `https://www.nabilbank.com/faqs` — FAQ: Deposits (score 0.7180)

```
Q: Who can open Nabil Gen-N Account?
A: Any Nepalese citizen 18 years and above can open an account under this scheme.
```

**[passage 4]** `https://www.nabilbank.com/product/current-account-individual` — Current Bank Accounts & Deposits in Nepal for Individuals (score 0.7109)

```
NABIL INVESTMENT BANKING LTD (NABIL INVEST) along with CG FINCO P LTD as the institutional shareholder to render investment banking related services.

Nabil Invest targets to establish itself as one of the leading Merchant Bankers in its short span of operation and as an Investment Banker with strong professional expertise in long run introducing innovative products and services in the Nepalese capital market with strict adherence to prevailing rules and regulations.

Learn More
Required Documents
Duly filled application form
Citizenship/Passport.

Passport size photograph.
```

**[passage 5]** `https://www.nabilbank.com/product/call-account-business` — Business Call Deposit Account in Nepal - Nabil Call Account for Corporates (score 0.7097)

```
account and power of attorney to account operators: as per the Acts, Constitution, financial and administrative bylaws governing the organization.

For Foreign currency (FCY) account: Approval from Nepal Rastra Bank or as per prevailing FCY regulation of Nepal Rastra Bank
Investment services through Nabil Invest
With the mission to be 1st Choice Provider of Complete Financial Solutions, we have ventured into capital market related activities and incepted a subsidiary- NABIL INVESTMENT BANKING LTD (NABIL INVEST) along with CG FINCO P LTD as the institutional shareholder to render investment banking related services.
```

</details>

**Grade:** `________________`

---

## 23. q16 [process] — **added**

**Question:** my sending cap is small after verifying myself how to increase

**Answer given:**

> To increase the transaction limit for your self-verified Nabil account, you will need to visit the bank and fill out a downloaded form after going to the "update limit" option within the manage account section. [https://www.nabilbank.com/faqs]

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.4055)

```
Q: I want to use full transaction limit in my self-verified account, what shall I do to get the full limit?
A: To increase the transaction limit for a self-verified Nabil account, you will have to go to update limit option available inside manage account and visit bank along with downloaded form.
```

**[passage 2]** `https://www.nabilbank.com/service/connect-ips` — Connect IPS (score 0.3010)

```
‘self-verify account’ option to self-verify the linked account.

This option will enable you to conduct transaction without visit to Nabil braches.

To increase the transaction limit for a self-verified Nabil account, you will have to go to update limit option available inside manage account and visit bank along with downloaded form.
```

**[passage 3]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.2953)

```
Q: How do I self-verify my account?
A: To verify account, follow the mentioned procedures Step 1: Go to link bank account under Bank Account > Manage Account to link your account. Step 2: In pending bank accounts list, click on the pending bank account and go option of self-verify account. Step 3: Based on the input information and automated process for self-verification, an OTP will be sent to the verified mobile number and email address that is registered at Nabil. Step 4: After the successful verification of One Time Password, the status of the linked account will change as ‘AUTOACCEPTAPPROVAL’. Step 5: The system will then generate two micro-deposit amounts that will be credited on the customer’s linked bank account. Step 6: You will now have to check your account and input the two micro-deposit amounts. Once both micro-deposit amounts are verified, the linked account will be verified automatically and the status of the account will change as ‘ACCEPTED.’ Step 7: Now the linked Nabil account can be used for normal transaction up to the specified transaction limit.
```

**[passage 4]** `https://www.nabilbank.com/product/-nabilnet-internet-banking` — NabilNet Internet Banking (score 0.2783)

```
open e-mail attachments from unverified/unexpected sources or instant message download links.

Delete such suspicious e-mail messages immediately.

Do not access Nabil Bank NetBanking or make payments using your Credit/Debit Card from shared or unprotected computers in public places.

Setup either email and/or SMS alerts on your Nabil Bank NetBanking for all transactions on your account(s).
```

**[passage 5]** `https://www.nabilbank.com/service/connect-ips` — Connect IPS (score 0.2734)

```
Manage Account to link your account.

Step 2: In pending bank accounts list, click on the pending bank account and go option of self-verify account.

Step 3: Based on the input information and automated process for self-verification, an OTP will be sent to the verified mobile number and email address that is registered at Nabil.

Step 4: After the successful verification of One Time Password, the status of the linked account will change as ‘AUTOACCEPTAPPROVAL’.

Step 5: The system will then generate two micro-deposit amounts that will be credited on the customer’s linked bank account.

Step 6: You will now have to check your account and input the two micro-deposit amounts.
```

</details>

**Grade:** `________________`

---

## 24. q22 [features] — **added**

**Question:** whats the point of foneloan if i already carry a credit card

**Answer given:**

> Nabil FoneLoan offers a contactless, paper-free banking service with a virtual credit card linked to a loan, unlike traditional credit cards which allow multiple transactions within a credit limit. FoneLoan requires each loan to be settled completely before another can be applied for, providing a different lending experience compared to credit cards. [https://www.nabilbank.com/faqs]

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.5854)

```
Q: Nabil FoneLoan service sounds more or less similar to Credit Card Service. How is it different?
A: Instead of receiving physical card, customer gets virtual credit card in FoneLoan, hence it can be regarded as Virtual Credit Card service. However, there are some definite differences as mentioned below: Nabil FoneLoan is a completely contact less paper free banking service with Virtual Credit Card linked to loan. No need to visit the bank and submit salary certificate while availing physical Credit Card service. Credit Card allows you to conduct multiple transactions staying within the overall credit limit. Whereas Nabil FoneLoan doesn’t allow multiple loans, even if the total amount of the loans is within the applicable credit limit of the customer. Each Nabil FoneLoan first needs to be settled completely, then only the customer can apply for another Nabil FoneLoan.
```

**[passage 2]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.5422)

```
Q: What is Nabil FoneLoan?
A: Nabil FoneLoan is an innovative digital lending service introduced by Nabil Bank to provide small short term pre-approved loans to individual customers instantly, through bank’s mobile banking application. It’s a Virtual Credit Card Service. Customer need to use Nabil Bank’s mobile banking application “Nabil SmartBank” to register and apply for Nabil FoneLoan. Loan disbursement happens automatically after customer input digital CVV, agreed terms & conditions and the loan amount is deposited to customer’s account instantly thru virtual credit card, with whole process completed within few minutes.
```

**[passage 3]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.5244)

```
Q: What are the major benefits of Nabil FoneLoan to customer?
A: Contact Less Digital Lending Experience: Entire lending process happens through mobile banking; No bank visit, No paper work, no hassle of conventional credit application process. Instant (pre-approved) Loan: All process of loan application, approval and disbursement done instantly at real time, within few minutes. Collateral Free Loan: Lending based on analytical study of customer’s banking transactions, no collateral required. Micro Loans: Can apply even for small loan amounts, up to 1 lakh.
```

**[passage 4]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.4848)

```
Q: Do I need to pledge a collateral at the bank to avail Nabil FoneLoan service?
A: No. Nabil FoneLoan is a collateral free loan.
```

**[passage 5]** `https://www.nabilbank.com/service/nepal-now` — Nepal Now (score 0.4792)

```
will function as a secure and convenient digital wallet, enabling tourists to carry out financial transactions seamlessly during their stay.

Features
•    Tourist can load funds using foreign-issued cards
•    QR-based payments across Fonepay merchants nationwide
•    Secure and user-friendly digital wallet experience
Expected Impacts
•    Improved convenience and safety for international tourists
•    Increased adoption of QR-based merchant payments
•    Higher spending across key tourism sectors (hotels, restaurants, transport, retail)
•    Strengthened digital payment infrastructure
•    Enhanced contribution of tourism to the national economy
Terms & Condition
Nepal Now App Terms & Condition
```

</details>

**Grade:** `________________`

---

## 25. q20 [process] — **added**

**Question:** can i clear the loan before time

**Answer given:**

> No, prepayment of the loan is not allowed. According to the passage for FoneLoan, prepayment before the maturity date is not permitted [https://www.nabilbank.com/faqs]. For auto loans, prepayment change will not be applicable in case of visa rejection [https://www.nabilbank.com/product/auto-loan]. The passages do not provide information on prepayment eligibility for other loan types.

<details><summary>the 5 passages it was written from</summary>

**[passage 1]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.5576)

```
Q: Is prepayment of the loan allowed?
A: No. Currently the loan tenure for Nabil FoneLoan is limited to maximum of just 30 days, hence the prepayment of loan before the maturity date, set by the customer, is not allowed.
```

**[passage 2]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.5505)

```
Q: What happens if the loan is overdue?
A: If the total payable amount (loan + interest) is not completely settled on the date of maturity, then amount remaining to be settled shall be considered overdue and will attract Daily Interest and late fees (per 30 late days) after maturity days. Any deposits made in the account after the maturity date will be automatically debited by the system, till the outstanding payable amount is fully settled. In-case of loan being in overdue status for extended period of time, the customer will be subject to bank’s recovery procedures and legal clauses applicable as per NRB regulations.
```

**[passage 3]** `https://www.nabilbank.com/faqs` — FAQ: Digital Solutions (score 0.5039)

```
Q: How does settlement of loan happen?
A: On loan maturity date, the principal amount plus applicable interest amount is automatically debited from your account and the loan is settled. You need to maintain the required balance in your account to settle the outstanding payable amount, otherwise the loan will go into overdue status. In case there is insufficient balance in your account than outstanding payable amount on maturity date, then your account shall be debited by all available balance on maturity date and every day thereafter until remaining payable amount is recovered in full. Daily interest amount and late fees will be applicable for late days after maturity date.
```

**[passage 4]** `https://www.nabilbank.com/product/education-loan` — Education Loan in Nepal – Student Loan for Study Costs (score 0.4626)

```
transaction volume of the borrower in the Bank’s Account.

The property proposed for the mortgage should have at least 8 feet wide motorable access.

If the property is 1 ropani or above in area then 10 feet wide motorable access is required.

In the case of Education Loans for Australia and New Zealand destinations, property having 4 feet access can be considered if the property is located in Kathmandu/Lalitpur Metropolitan city.

In the case of an Education loan for Australia and New Zealand destinations, the customer can prepay the outstanding amount within one year time but the loan should be active for at least 1 year as such file closure and property release before one year is not allowed except visa rejection case.

Prepayment change will not be applicable in case of visa rejection.
```

**[passage 5]** `https://www.nabilbank.com/product/auto-loan` — Auto Loan in Nepal – Car & Vehicle Financing at Low Interest Rates (score 0.4502)

```
to 7 Years Up to 60% of VAT Bill New Vehicle (Private - EV) Upto 8 million Upto 7 years Upto 60% of VAT bill New Vehicle (Commercial)-Fuel Based Not

Applicable Up to 6 Years Up to 70% of VAT Bill and land and/or building with minimum 50% Distress Value covering the loan size Used Vehicle (Private) Up to NPR 8 million 6 years but the age of the vehicle should not exceed a maximum of seven years at the time of loan maturity Up to 50% of the value of the vehicle at the time of valuation Refinance (Terminating Line) Up to NPR 8 million Remaining tenure with BFIs st the time of takeover but age of the vehicle should not exceed a maximum of seven years from the date of registration or at the time of loan maturity Up to 50% of the value of the vehicle at the time of valuation Commercial
```

</details>

**Grade:** `________________`

---
