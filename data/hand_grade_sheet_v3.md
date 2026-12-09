# Hand-grading sheet v3

25 answers from `groq:openai/gpt-oss-120b` on Groq, with the same retrieval and prompts as the local pipeline (`rerank_b`, 768-chunk index). The same 25 questions as rounds 1 and 2, in a new order.

Fill in **Grade** and **Reason** for each item. Nothing here shows earlier grades, earlier answers, or any machine grading.

The model writes citations as `【1】`; they are shown here as `[1]`, the form the pipeline maps to a URL. The wording is otherwise the model's own.

## Rubric

- **correct** — every fact is supported by the cited page AND no condition that changes what the customer should do is missing
- **partial** — facts supported, but a relevant condition/option is missing or merged
- **wrong** — any unsupported fact, wrong number, or a wrong refusal

Each item gives the answer, then the full text of every page it cited. Passages that were retrieved but *not* cited follow in a separate block, so an unsupported-looking fact can be traced to a passage the answer failed to credit.

---

## 1. `q20` — process

**Question:** can i clear the loan before time

**Answer:**

> For a Nabil FoneLoan you cannot pay it off early; pre‑payment is not allowed [1].  
>
> For an Education loan to Australia or New Zealand you may prepay the outstanding amount within one year, provided the loan has been active for at least one year and the file has not been closed or the property released (except in a visa‑rejection case) [3].  
>
> The passages do not give information about early repayment for any other Nabil loan products.

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The answer accurately distinguishes FoneLoan, where early repayment is not allowed, from the Australia/New Zealand education-loan exception. It includes the one-year active-loan condition and the stated exception for visa rejection. |

<details><summary><b>Cited pages (5)</b> — check every fact against these</summary>

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#f94c54b0-ddc1-42c7-bdcc-65ae1f4fd62a`

```
Q: Is prepayment of the loan allowed?
A: No. Currently the loan tenure for Nabil FoneLoan is limited to maximum of just 30 days, hence the prepayment of loan before the maturity date, set by the customer, is not allowed.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#a7507d07-3317-4af4-8706-fce718250180`

```
Q: What happens if the loan is overdue?
A: If the total payable amount (loan + interest) is not completely settled on the date of maturity, then amount remaining to be settled shall be considered overdue and will attract Daily Interest and late fees (per 30 late days) after maturity days. Any deposits made in the account after the maturity date will be automatically debited by the system, till the outstanding payable amount is fully settled. In-case of loan being in overdue status for extended period of time, the customer will be subject to bank’s recovery procedures and legal clauses applicable as per NRB regulations.
```

**https://www.nabilbank.com/product/education-loan**  
*Education Loan in Nepal – Student Loan for Study Costs* · `product-education-loan#5`

```
and New Zealand destinations, property having 4 feet access can be considered if the property is located in Kathmandu/Lalitpur Metropolitan city.

Terms & Conditions
Identification
- In the case of an Education loan for Australia and New Zealand destinations, the customer can prepay the outstanding amount within one year time but the loan should be active for at least 1 year as such file closure and property release before one year is not allowed except visa rejection case. Prepayment change will not be applicable in case of visa rejection.

Fees & Charges
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#862d3d73-00f1-4e5d-bebb-8b256b6788d2`

```
Q: How does settlement of loan happen?
A: On loan maturity date, the principal amount plus applicable interest amount is automatically debited from your account and the loan is settled. You need to maintain the required balance in your account to settle the outstanding payable amount, otherwise the loan will go into overdue status. In case there is insufficient balance in your account than outstanding payable amount on maturity date, then your account shall be debited by all available balance on maturity date and every day thereafter until remaining payable amount is recovered in full. Daily interest amount and late fees will be applicable for late days after maturity date.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Share loan* · `faqs#203c6229-3c68-414d-9ffb-62ab1674bcbe`

```
Q: What is Waiting Period?
A: The critical illness coverage for eligible new saving accountholders commences only after the 30 days from such account opening date i.e. during such period there should not be any symptom of critical illness to the account holder. This period is not applicable to existing saving account holder of the Bank mentioned in 6. above.
```

</details>

<details><summary>Other passages retrieved, not cited (0)</summary>

</details>

---

## 2. `q01` — fees

**Question:** how much do i pay to put a nabil qr at my shop

**Answer:**

> The enrollment fee for a Nabil QR merchant is NPR 200, and the transaction fee is currently waived[1].

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The cited FAQ states that the QR merchant registration fee is NPR 200 and the transaction fee is currently waived. |

<details><summary><b>Cited pages (3)</b> — check every fact against these</summary>

**https://www.nabilbank.com/faqs**  
*FAQ: Merchant Acquiring* · `faqs#d13c88ce-9805-4339-a661-033a2baa9813`

```
Q: What are the fees and charges levied to the merchant to get enrolled into Nabil QR merchantship?
A: Currently, we are waiving off transaction fee and only the registration fee of NPR 200 shall be levied to merchant.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Merchant Acquiring* · `faqs#079625fb-dd64-4080-b52d-9614be034780`

```
Q: What are the fees and charges levied to the merchant to get enrolled into Nabil POS merchantship?
A: Currently, the following are the standard charges levied: MSF for POS Card Type Rate On Us 1.00% Off Us Domestic 2.00% Off Us International 3.00% These charges are subject to negotiation between bank and merchant.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Merchant Acquiring* · `faqs#cbce636a-5257-47ba-a46f-2a092e93eb6e`

```
Q: What is the QR transaction limits to customers?
A: Limit per transaction: NPR 100,000 Limit per Month: NPR 1000,000 However, this restriction also depends on mobile banking app of different banks. For any further queries, please contact Customer Care For any further queries, please contact Customer Care at 01-5970015 or customercare@nabilbank.com / card@nabilbank.com.
```

</details>

<details><summary>Other passages retrieved, not cited (2)</summary>

**https://www.nabilbank.com/service/nabil-qr-code**  
*Nabil QR* · `service-nabil-qr-code#2`

```
payment is done automatically to their bank account on daily basis.

Merchant can settle the payment manually as well which can be instant.

If the merchant have many outlets then merchant shall request Bank to register each outlet as sub-merchant by providing the name and phone number of the person at Point of sale.

It can generally take 2-3 working days for the dispute to be resolved, however, it also depends on details, supporting document/evidence bank receive from merchant/customer.

A merchant with all necessary required documents can be enrolled within the span of 2-3 working days.

With the use of the Fonepay merchant app/web portal, the merchant can track the payments on real time basis.

View More
```

**https://www.nabilbank.com/service/nabil-qr-code**  
*Nabil QR* · `service-nabil-qr-code#1`

```
all over Nepal.

Any customer’s having Fonepay enabled mobile banking/digital wallets can now scan the Nabil QR to make payments to the merchants.

With presence of over 13 million users and 50 plus partners bank’s mobile/inter-banking systems and digital wallets, virtually everyone in Nepal can now make payments via Nabil QR.

Key Features
Instantaneous payments
Digital cashless payments
Instantly receive payments directly into your bank account
Earn Merchant Rewards on transactions
Web/Mobile portal provided to monitor transactions
Possible to refund the transactions
Required Documents
QR Agreement
FAQs
The settlement of the merchant’s payment is done automatically to their bank account on daily basis.

Merchant can settle the payment manually as well which can be instant.
```

</details>

---

## 3. `q19` — eligibility

**Question:** is any security needed for foneloan

**Answer:**

> No, Nabil FoneLoan does not require any security or collateral; it is a collateral‑free loan[4].

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The cited FAQ explicitly states that Nabil FoneLoan is collateral-free. |

<details><summary><b>Cited pages (5)</b> — check every fact against these</summary>

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#76bb726c-113c-4258-afa4-d6f594cbdcbd`

```
Q: Do I need to submit any document to avail Nabil FoneLoan Service?
A: No. If you already have a bank account in Nabil Bank, then you will not have to submit any additional document to avail Nabil FoneLoan Service. It’s a paper free lending service. However, if you don’t have a bank account in Nabil Bank or have dormant account, you will have to submit necessary documents to Bank for the same.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#b1ab81e4-74da-406d-a1b1-6b61f96801c2`

```
Q: Do I need to present my source of income or salary certificate to avail Nabil FoneLoan Service?
A: No. For Nabil FoneLoan, credit assessment of your account is done by Decision Analytics software, which studies the transaction history of your salary account. Hence, an additional document for source of income like salary certificate is not required.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#6e2de4e9-65f7-43a7-b2d8-02997c97b212`

```
Q: Do I need to be a mobile banking customer to be able to use Nabil FoneLoan?
A: Yes. As Nabil FoneLoan is executed and delivered through mobile banking, you need to be registered for Nabil Bank’s mobile banking service and have Nabil Smart Bank application installed in your mobile phone. If you have a bank account but not registered for mobile banking service, then you will have to download the Nabil Bank’s mobile banking application “Nabil SmartBank” from Google Play Store or Apple App Store and self -register. You can also go to http://onelink.to/cxt9hv for download of the app. Then for Nabil FoneLoan service, you can simply click the FoneLoan icon displayed on the landing page of your mobile banking application and register by providing your email address and other details.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#b6c5fb5a-99c7-43a3-b19d-04fe10359a69`

```
Q: Do I need to pledge a collateral at the bank to avail Nabil FoneLoan service?
A: No. Nabil FoneLoan is a collateral free loan.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#f027ab51-0726-4c68-adf4-3a03a8e5cf4b`

```
Q: Nabil FoneLoan service sounds more or less similar to Credit Card Service. How is it different?
A: Instead of receiving physical card, customer gets virtual credit card in FoneLoan, hence it can be regarded as Virtual Credit Card service. However, there are some definite differences as mentioned below: Nabil FoneLoan is a completely contact less paper free banking service with Virtual Credit Card linked to loan. No need to visit the bank and submit salary certificate while availing physical Credit Card service. Credit Card allows you to conduct multiple transactions staying within the overall credit limit. Whereas Nabil FoneLoan doesn’t allow multiple loans, even if the total amount of the loans is within the applicable credit limit of the customer. Each Nabil FoneLoan first needs to be settled completely, then only the customer can apply for another Nabil FoneLoan.
```

</details>

<details><summary>Other passages retrieved, not cited (0)</summary>

</details>

---

## 4. `q43` — features

**Question:** how fast do i get cash against gold

**Answer:**

> You will receive the cash within 1 hour of the loan being approved[1][2].

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The cited Gold Loan page explicitly says customers can receive funds within one hour of loan approval. |

<details><summary><b>Cited pages (2)</b> — check every fact against these</summary>

**https://www.nabilbank.com/product/nabil-instant-gold-loan**  
*Gold Loan in Nepal - Instant Loan Against Gold in 1 Hour* · `product-nabil-instant-gold-loan#0`

```
Nabil Instant Gold Loan
Nabil Instant Gold Loan provides the customer with a quick and reliable financing solution, allowing them to leverage the value of their gold assets with ease.

The customer can receive funds within 1 hour of loan approval.

The loan is offered at highly competitive rates, making it an affordable option for managing immediate financial needs.

The process is straightforward, requiring minimal paperwork.
```

**https://www.nabilbank.com/product/nabil-instant-gold-loan**  
*Gold Loan in Nepal - Instant Loan Against Gold in 1 Hour* · `product-nabil-instant-gold-loan#1`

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
- Citizenship Copy of applicant and nominee
- Photo of applicant and nominee
- Invoice mandatorily required in case of loan amount of more than Rs. 1 million
- Gold to be pledged as collateral
```

</details>

<details><summary>Other passages retrieved, not cited (3)</summary>

**https://www.nabilbank.com/product/nabil-dhukka-sun-kharid-karja**  
*Loan to Buy Gold in Nepal - Nabil Dhukka Sun Kharid Karja* · `product-nabil-dhukka-sun-kharid-karja#1`

```
be returned upon full repayment of the loan.

Enjoy flexible repayment options with loan amounts up to NPR 1 million and tenures of up to 10 years.

Available Branches
Inside Valley: New Road, Koteshwor
Outside Valley: Butwal-Yogikuti, Chipledhunga, Nepalgunj-Bhanubhakta Chowk, Narayangadh-Milan Road
Features of Nabil Dhukka Sun Kharid Karja
Competitive Interest rate
Up to 70% Financing of FMV
Free Insurance
Get Delivery Order within 1 hour
Available Merchants

https://www.nabilbank.com/merchants
Required Documents
- Citizenship Copy of applicant and nominee
- Photo of applicant and nominee
- Quotation of gold jewelry from registered jewelry merchant
- Invoice of gold jewelry
```

**https://www.nabilbank.com/product/solution-for-exporters**  
*Solution for Exporters* · `product-solution-for-exporters#1`

```
for added convenience.

Nabil Bank helps manage the risk involved in export through
- Foreign exchange management service
- Marine insurance services

Payment Services
- Advance Payments
- Letter of Credit (LC)
- Back to Back Letter of Credit
- Guarantees (or Standby Letter of Credit)
- Cash Against Documents (CAD)
- Export Incentives reimbursements

Special Benefits
- Complete End-to-end service
- Credit Facilities to finance your production for export. For more information, Click Here
- Extensive network of global correspondent relationship for fast and cost-effective payment
- Insurance services for securing your exports
- Quick and easy processing
- Advisory services for all regulatory and procedural requirements
- Competitive Fees and Charges
```

**https://www.nabilbank.com/individual**  
*Personal Banking Services | Accounts, Loans & More - For Individuals* · `individual#2`

```
registered jeweler merchants.

With financing of up to 70% of the jewelry’s value, you can own the gold you desire while paying in affordable EMIs.

The purchased gold is held as collateral and will be returned upon full repayment of the loan.

Enjoy flexible repayment options with loan amounts up to NPR 1 million and tenures of up to 10 years.

Learn More
Nabil Karmashil Bachat Khata
Nabil Karmashil Bachat Khata
Nabil Karmashil Bachat Khata is introduced to facilitate the easy circulation of savings of employed person inside and outside of the country.

Learn More
Apply Now
video KYC
video KYC
Nabil Video KYC
is a smart and hassle-free way to complete
KYC
for your account without having to visit the Bank.
```

</details>

---

## 5. `q42` — process

**Question:** forgot my card pin how to make a new one at the atm

**Answer:**

> Use the Nabil Green PIN service at any Nabil ATM — it lets you generate or reset a PIN without visiting a branch. The steps are:
>
> 1. Insert your card in a Nabil ATM.  
> 2. Select your preferred language.  
> 3. Choose the **“Generate OTP for PIN”** option.  
> 4. The ATM pushes the card back out.  
> 5. You will receive an OTP on your registered mobile; re‑insert the card into the ATM.  
> 6. Select your preferred language again.  
> 7. Enter the OTP in the **“Enter OTP to change your PIN”** option.  
> 8. Set the new PIN and confirm it.  
> 9. Remove the card after the PIN change is successful.  
>
> This process can be used for a new PIN after receiving a card or for resetting an existing PIN [1][2].

| | |
|---|---|
| **Grade** | correct |
| **Reason** | All nine steps and the use of Green PIN for both new PIN generation and resetting an existing PIN match the cited instructions. |

<details><summary><b>Cited pages (2)</b> — check every fact against these</summary>

**https://www.nabilbank.com/service/green-pin**  
*Green PIN* · `service-green-pin#1`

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

**https://www.nabilbank.com/service/green-pin**  
*Green PIN* · `service-green-pin#0`

```
Green PIN
Nabil Green PIN, is an instant, secured, and paperless method of generating/regenerating Personal Identification Number (PIN) for cardholders through a wide NABIL ATM network.

This is a modern and seamless way to generate a new PIN or reset PIN without a bank counter visit.

This Self-Service functionality eliminates the need for tamper-proof envelopes and other paper documentation offering an eco-friendly solution.

The digital initiative by Nabil Bank is not only convenient but contributes to environmental protection
Process for Nabil Green PIN Generation
The process is applicable for new PIN generation after a new Nabil Card is received or for resetting the existing PIN.
```

</details>

<details><summary>Other passages retrieved, not cited (3)</summary>

**https://www.nabilbank.com/service/nabil-visa-international-debit-card**  
*Nabil Visa International Debit Card - Best International Debit Card* · `service-nabil-visa-international-debit-card#0`

```
Nabil Visa - International
You can utilize the Funds in your FCY account via Nabil International Debit Cards. Enjoy physical travel to abroad by withdrawing Cash from ATM or make POS transaction. You can also make Online transaction in globally excluding India through this card.

Features
Accessibility
- Valid Worldwide excluding India.
- Validity of 4 Years
- Widely Accepted in ATM, POS & Ecom transaction which accepts VISA Brand Card

Technology
- Eco-Friendly Green PIN, Paperless PIN Generation through Nabil ATM
- Easy Tap & Pay contactless technology that doesn’t require PIN verification for the transaction *
- Real-time access to card transaction, status, pin refresh with Nabil SmartBank
```

**https://www.nabilbank.com/product/nabil-gen-n-account**  
*Nabil Gen-N Savings Account* · `product-nabil-gen-n-account#3`

```
under this scheme is free.

You can apply for this account online or by visiting the nearest branch.

Click
here
to open your account online now.

e- Secure is a service from NABIL Bank in association with Visa and MasterCard that lets you shop online securely with your existing NABIL Bank debit, credit and pre-paid card which may be used only on merchant websites that subscribe to services of "Verified By Visatm" (VbV) and MasterCard® SecureCodetm.

3D Secure Service provides you with a ONE TIME PASSWORD (OTP) to protect your online transactions just like you use your PIN at the ATM.

Under remittance there is facility of ABBS all over the Nepal, 50% discount SWIFT facility and free stop payment.

Any Nepalese citizen 18 years and above can open an account under this scheme.

View More
```

**https://www.nabilbank.com/faqs**  
*FAQ: Deposits* · `faqs#cceaddca-3d6b-4cb3-a251-2c155a9ad240`

```
Q: What is Nabil e-secure?
A: e- Secure is a service from NABIL Bank in association with Visa and MasterCard that lets you shop online securely with your existing NABIL Bank debit, credit and pre-paid card which may be used only on merchant websites that subscribe to services of "Verified By Visatm" (VbV) and MasterCard® SecureCodetm. 3D Secure Service provides you with a ONE TIME PASSWORD (OTP) to protect your online transactions just like you use your PIN at the ATM.
```

</details>

---

## 6. `q17` — features

**Question:** how much can foneloan give me and for how many months

**Answer:**

> Nabil FoneLoan can provide a loan of up to NPR 1 lakh per the current loan‑amount range, and the loan tenure can be from 1 day up to 30 days (about one month)[1]. The product description also notes that “micro loans” can be as high as NPR 2 lakh, but the FAQ‑listed maximum limit remains NPR 1 lakh[4].

| | |
|---|---|
| **Grade** | partial |
| **Reason** | The 1-day-to-30-day tenure and NPR 1 lakh FAQ maximum are supported, and the answer notes the separate service-page claim of up to NPR 2 lakh. However, it leaves the customer with two conflicting maximum amounts rather than clearly resolving which limit applies. |

<details><summary><b>Cited pages (5)</b> — check every fact against these</summary>

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#18dff22c-83de-4e53-85f7-d5901975c69d`

```
Q: What is the range for loan amount and loan tenure of Nabil FoneLoan?
A: Currently, the applicable range for loan amount is up to NPR 1, 00,000/- and applicable range for loan tenure is 1 day to 30 days.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#f94c54b0-ddc1-42c7-bdcc-65ae1f4fd62a`

```
Q: Is prepayment of the loan allowed?
A: No. Currently the loan tenure for Nabil FoneLoan is limited to maximum of just 30 days, hence the prepayment of loan before the maturity date, set by the customer, is not allowed.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#92f42813-8e88-4957-b9e9-bab4c1ca1d21`

```
Q: How is the loan amount limit for a customer determined?
A: Along with identifying the eligible customers for Nabil FoneLoan, Decision Analytics software also determines the applicable loan amount limit for each eligible customer. If the Decision Analytics determines the loan limit of an eligible customer to be NPR 75,000 then he/she will be allowed to take loan for amount below or equal to NPR 75,000. Currently, the maximum loan limit allowed to an eligible customer for Nabil FoneLoan is NPR 1 lakh.
```

**https://www.nabilbank.com/service/nabil-foneloan**  
*Nabil FoneLoan* · `service-nabil-foneloan#0`

```
Nabil FoneLoan
An innovative digital lending service that provides small short-term pre-approved loans instantly through the nBank app.

So, why wait to enjoy what you want when you can have it with Nabil Fone Loan
Benefits to Customer
- Contact-less Digital Lending Experience : Entire lending process happens through mobile banking; No bank visit, No paperwork, no hassle of conventional credit application process.
- Instant (pre-approved) Loan : All process of a loan application, approval and disbursement done instantly at real time, within few minutes.
- Collateral Free Loan : Lending based on analytical study of customer’s banking transactions, no collateral required.
- Micro Loans : Can apply even for small loan amounts up to NPR 2 lakh.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#0cd89d1a-c482-4760-89ce-99e37452d36d`

```
Q: What happens if I have to leave the company I am working with and have Nabil FoneLoan outstanding in my name?
A: You will have to settle the due amount for any FoneLoan you may avail. Once you leave the company you are working with you will be ineligible to avail FoneLoan unless you join any other company and have salary account in Nabil (subject to eligibility performed from analytics software).
```

</details>

<details><summary>Other passages retrieved, not cited (0)</summary>

</details>

---

## 7. `q06` — fees

**Question:** when does interest get added to my savings

**Answer:**

> Interest begins to accrue on a savings account as soon as the account is open, active and funded with the required amount [1]. The passages do not state the specific interval (e.g., monthly or quarterly) at which the accrued interest is actually added to the account.

| | |
|---|---|
| **Grade** | partial |
| **Reason** | The cited FAQ supports accrual once the account is open, active, and funded, and the answer correctly says the posting interval is not stated. However, it omits the cited condition that a savings balance below NPR 15,000 receives no interest. |

<details><summary><b>Cited pages (2)</b> — check every fact against these</summary>

**https://www.nabilbank.com/faqs**  
*FAQ: Account Opening* · `faqs#2a6a9fe5-b52b-43a7-a07a-25e2253c9032`

```
Q: When does my new account begin to accrue interest?
A: Interest bearing accounts will begin accruing interest once the account is open, active and funded with the required amount of fund {refer point no. 6}.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Account Opening* · `faqs#fe70474f-da5e-4cc6-81d2-c51bb1a246dd`

```
Q: Is there a minimum and maximum balance requirement?
A: You need to maintain minimum balance of Rs. 500/- at any point of time in both (Checking & Savings) accounts. However, if there is balance less than Rs. 15,000/- in savings account then no interest will be provided. Similarly, if there is a nil balance in the accounts for 3 months, we may close the account.
```

</details>

<details><summary>Other passages retrieved, not cited (3)</summary>

**https://www.nabilbank.com/product/regular-fixed-deposit**  
*Regular Fixed Deposit* · `product-regular-fixed-deposit#0`

```
Regular Fixed Deposit
A great way to grow your savings with utmost safety. This scheme provides the simplified and hassle free process to manage your deposit with high returns.

Special Benefit
- Attractive interest rates. Click here
- Interest payment every quarter.
- Up to 90% loan on the fixed deposit amount.
```

**https://www.nabilbank.com/product/nabil-premium-payroll-savings**  
*Nabil Premium Payroll Savings* · `product-nabil-premium-payroll-savings#0`

```
Nabil Premium Payroll Savings
As a working professional, you demand the very best of service for yourself – there are no compromises when it comes to quality. The Nabil Premium Payroll Savings Account is designed to provide you myriads of benefits and add-on features that depict your lifestyle.

- Interest Rate
- Minimum Deposit: Nil
- Interest Rate 2.77
```

**https://www.nabilbank.com/product/savings-account**  
*Business Savings Account - Nabil Corporate Savings Deposit for Nonprofits* · `product-savings-account#0`

```
Savings Account
Manage your funds by opening Savings account with interest in addition. This deposit product is designed for non- profit making institutions like NGOs, INGOs, Trusts, Clubs and such other organizations.
Features
Free cheque book issuance
Free Account Statement
Attractive
interest rates
Free issuance of Nabil Net (Internet Banking)
e@Nabil- the great corporate account operational solution
Available in Nepalese & Foreign currencies*
Eligibility
Non-profit making Institutions as per the circular of Nepal Rastra Bank.
```

</details>

---

## 8. `q15` — process

**Question:** steps to confirm my own acount in the app

**Answer:**

> 1. Open **Bank Account > Manage Account** and select **Link Bank Account**.  
> 2. In the **Pending Bank Accounts** list, click the pending account and choose **Self‑verify account**.  
> 3. An OTP is sent to the mobile number and email you have registered with Nabil; enter the OTP to confirm it.  
> 4. After the OTP is verified, the account status changes to **AUTOACCEPTAPPROVAL**.  
> 5. The system credits two micro‑deposit amounts to the linked account.  
> 6. Check your account, note the two amounts, and enter them in the app.  
> 7. Once both micro‑deposit amounts are verified, the account status changes to **ACCEPTED** and can be used for normal transactions [1].

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The self-verification steps, OTP sent to the registered mobile number and email, two micro-deposits, and final ACCEPTED status are all supported by the cited FAQ. |

<details><summary><b>Cited pages (2)</b> — check every fact against these</summary>

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#9c34b1e8-cbd8-4372-bc77-37cc2b30de53`

```
Q: How do I self-verify my account?
A: To verify account, follow the mentioned procedures Step 1: Go to link bank account under Bank Account > Manage Account to link your account. Step 2: In pending bank accounts list, click on the pending bank account and go option of self-verify account. Step 3: Based on the input information and automated process for self-verification, an OTP will be sent to the verified mobile number and email address that is registered at Nabil. Step 4: After the successful verification of One Time Password, the status of the linked account will change as ‘AUTOACCEPTAPPROVAL’. Step 5: The system will then generate two micro-deposit amounts that will be credited on the customer’s linked bank account. Step 6: You will now have to check your account and input the two micro-deposit amounts. Once both micro-deposit amounts are verified, the linked account will be verified automatically and the status of the account will change as ‘ACCEPTED.’ Step 7: Now the linked Nabil account can be used for normal transaction up to the specified transaction limit.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#b88e39b1-7b17-4a0a-92f4-f3a5992b8a63`

```
Q: How do I link my bank account?
A: Step 1: Log-in to connectIPS with your username and password Step 2: Select ‘Bank Account’ from Dashboard Step 3: Select ‘Link Account’ Step 3: Fill your Nabil account details) Step 4: Select ‘Send for Approval’ Step 5: Download the linked bank account form You then need to carry the downloaded and duly signed linked bank account form to your branch for one-time verification and activation of Nabil account. Alternatively, you can select ‘self-verify account’ option to self-verify the linked account. This option will enable you to conduct transaction without visit to Nabil braches.
```

</details>

<details><summary>Other passages retrieved, not cited (3)</summary>

**https://www.nabilbank.com/service/connect-ips**  
*Connect IPS* · `service-connect-ips#2`

```
bank's policy.

Once your Nabil account is enabled for this option, the ‘self-verify account’ option will appear in your pending bank account list.

To verify account, follow the mentioned procedures
Step 1: Go to link bank account under Bank Account > Manage Account to link your account.

Step 2: In pending bank accounts list, click on the pending bank account and go option of self-verify account.

Step 3: Based on the input information and automated process for self-verification, an OTP will be sent to the verified mobile number and email address that is registered at Nabil.

Step 4: After the successful verification of One Time Password, the status of the linked account will change as ‘AUTOACCEPTAPPROVAL’.
```

**https://www.nabilbank.com/product/-nabilnet-internet-banking**  
*NabilNet Internet Banking* · `product-nabilnet-internet-banking#4`

```
above steps
- If your selection is Device Based, you need to follow the additional steps mentioned below
- Click on “Generate Activation Code”

Steps for Registration
- The system will deliver the activation code to your registered Email ID and Mobile Number
- Click on “Download MobiToken App” and input 5 digits activation code received in your Email ID and Mobile Number
- Select your “Device Type” (J2ME, BlackBerry & Android) you want to install the app on
- Click on “Submit”
- Create your “MPIN” & Re-enter it
- Click on “Submit” and it will navigate you (User) to download application
- Click on “Download and Acknowledge Button”
- Click on “Ok” to download application in the desired location
- Once downloaded, you can install the same in your mobile too
```

**https://www.nabilbank.com/service/green-pin**  
*Green PIN* · `service-green-pin#1`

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

</details>

---

## 9. `q40` — process

**Question:** what time do branches shut on weekdays

**Answer:**

> Branches operate from 09:00 AM to 04:00 PM on Monday‑to‑Friday [3]. Some locations also offer an Evening Counter/Extended Banking Service that remains open until 05:30 PM on weekdays [1].

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The cited business-hours page gives standard Monday-to-Friday hours as 9:00 AM to 4:00 PM and lists selected branches with extended weekday service until 5:30 PM. |

<details><summary><b>Cited pages (3)</b> — check every fact against these</summary>

**https://www.nabilbank.com/content/business-hours**  
*Business Hours* · `content-business-hours#3`

```
Evening Counter/Extended Banking Service Hours
Province | Branch | Transaction Hours
Koshi | Biratnagar, Birtamode(BNC) | 04:30 PM to 05:30 PM (Monday to Friday)
Madesh | Birgunj | 04:30 PM to 05:30 PM (Monday to Friday)
Bagmati | Teendhara, Lalitpur | 04:30 PM to 05:30 PM (Monday to Friday)
Gandaki | Pokhara | 04:30 PM to 05:30 PM (Monday to Friday)
Lumbini | Butwal | 04:30 PM to 05:30 PM (Monday to Friday)
Sudur Paschim | Dhangadi | 04:30 PM to 05:30 PM (Monday to Friday)
Karnali | Surkhet
```

**https://www.nabilbank.com/content/business-hours**  
*Business Hours* · `content-business-hours#2`

```
365 Days Counter ##
Province | Branch | Transaction Hours
Koshi | Biratnagar | All branches except Teendhara 09:00 AM to 01:00 PM Teendhara Branch 01:00 PM to 04:00 PM
Madesh | Birgunj | All branches except Teendhara 09:00 AM to 01:00 PM Teendhara Branch 01:00 PM to 04:00 PM
Bagmati | Teendhara,Lalitpur | All branches except Teendhara 09:00 AM to 01:00 PM Teendhara Branch 01:00 PM to 04:00 PM
Gandaki | Pokhara | All branches except Teendhara 09:00 AM to 01:00 PM Teendhara Branch 01:00 PM to 04:00 PM
Lumbini | Butwal, Nepalgunj (Dhambojhi Chowk) | All branches except Teendhara 09:00 AM to 01:00 PM Teendhara Branch 01:00 PM to 04:00 PM
Sudur Paschim | Dhangadi | All branches except Teendhara 09:00 AM to 01:00 PM Teendhara Branch 01:00 PM to 04:00 PM
```

**https://www.nabilbank.com/content/business-hours**  
*Business Hours* · `content-business-hours#1`

```
Monday to Friday | 09:00 AM to 4:00 PM
Extended Banking/ Holiday Counter Business Hour
Holiday Counter Banking Service Hours as per NRB Provision #
Province | Branch | Transaction Hours
Koshi | Dharan,Itahari, Damak, Birtamod | 09:00 AM to 01:00 PM
Madesh | Janakpur (Pidarichowk) | 09:00 AM to 01:00 PM
Bagmati | Hetauda, NewRoad, Bijulibazar, Maharajgunj, Kaushaltar, Narayangadh | 09:00 AM to 01:00 PM
Lumbini | Bhairahawa, Ghorahi | 09:00 AM to 01:00 PM
Karnali | Surkhet | 09:00 AM to 01:00 PM
```

</details>

<details><summary>Other passages retrieved, not cited (2)</summary>

**https://www.nabilbank.com/faqs**  
*FAQ: Payments for Convera* · `faqs#7493ca1c-3f41-4e26-9096-fd78fd043eb7`

```
Q: When will the payment amount be sent to Convera?
A: If customers visit the branch, provide all the documents, deposits the amount and completes the process within 4:00 PM from Sunday to Thursday and 1:00 PM on Friday, such payments shall be sent on the same day. Other requests on working days received after the cut off time mentioned above shall be processed on the next working day to Convera. No transaction shall be done on holidays but customers can still send money to Convera’s NPR account through RTGS or IPS.
```

**https://www.nabilbank.com/product/payments-for-convera**  
*Payments for Convera* · `product-payments-for-convera#3`

```
Convera’s payment, however, the customer have to fill up an additional KYC document and provide identification (Citizenship, Passport) at the bank.

- If customers visit the branch, provide all the documents, deposits the amount and completes the process within 4:00 PM from Sunday to Thursday and 1:00 PM on Friday, such payments shall be sent on the same day.
- Other requests on working days received after the cut off time mentioned above shall be processed on the next working day to Convera.
- No transaction shall be done on holidays but customers can still send money to Convera’s NPR account through RTGS or IPS.
```

</details>

---

## 10. `q05` — fees

**Question:** do i need to keep money sitting in the account at all times

**Answer:**

> Yes. Nabil Bank requires you to keep at least Rs. 500 in both checking and savings accounts at all times; otherwise a nil balance for three months can lead to account closure, and balances below Rs. 15,000 in a savings account will not earn interest[1].

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The answer accurately reports the NPR 500 minimum balance, the no-interest threshold below NPR 15,000 for savings accounts, and the possibility of closure after three months at nil balance. |

<details><summary><b>Cited pages (3)</b> — check every fact against these</summary>

**https://www.nabilbank.com/faqs**  
*FAQ: Account Opening* · `faqs#fe70474f-da5e-4cc6-81d2-c51bb1a246dd`

```
Q: Is there a minimum and maximum balance requirement?
A: You need to maintain minimum balance of Rs. 500/- at any point of time in both (Checking & Savings) accounts. However, if there is balance less than Rs. 15,000/- in savings account then no interest will be provided. Similarly, if there is a nil balance in the accounts for 3 months, we may close the account.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Deposits* · `faqs#60645a04-20e9-4f15-80c4-02fe9e30cddb`

```
Q: How can I avail this benefit if I already have a Saving Account in the Bank?
A: For first time coverage, all existing saving account holder having day end balance of NPR 100,000 on previous day of scheme/feature launch date are covered. To continue coverage under this scheme after covered for first time, such account holders need to maintain NPR 100,000 or above balance in their saving account for whole month of any Nepali month in future.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Share loan* · `faqs#41ea108c-d435-4f60-b1d0-0134672779d4`

```
Q: How can I avail this benefit if I don't have any Saving Account in the Bank?
A: This plan covers New Saving Account Holders who open saving account with the Bank after launch of this scheme/feature. For first time coverage, such New Saving Account must have balance of NPR 25,000 or above as at Nepali month end in which the account is opened. Insurance coverage starts from Account Opening Date. To continue coverage under this scheme after covered for first time, such account holders need to maintain NPR 25,000 or above balance in their saving account whole month of any Nepali month in future.
```

</details>

<details><summary>Other passages retrieved, not cited (2)</summary>

**https://www.nabilbank.com/product/personal-overdraft**  
*Personal Overdraft Loan in Nepal - Overdraft Account in Nepal* · `product-personal-overdraft#2`

```
of funds at all times
- Interest charged only on funds utilized
- Continuous guidance & advisory services through dedicated relationship managers

Terms & Conditions
- Loan to value should be 50% of the fair market value of the property or as per NRB's guidelines. LTV however shall not be more than 80% of distress value.
- Interest to be served on a monthly basis whereas principal to be serviced on an annual basis if not renewed at maturity/expiry.
- The total monthly repayment obligation of the borrower should not exceed 50% of the borrower’s gross income after deducting other bank's EMI obligation if any.
- Disclosed income must be substantiated by the transaction volume of the Bank account.
```

**https://www.nabilbank.com/product/standing-instructions**  
*Stand-In Instructions* · `product-standing-instructions#0`

```
Standing Instructions
Standing Instruction is a smart automated method of managing fund transfers in different accounts. The facility helps save time and administrative hassles with regular transfer or transfer of funds in the desired account without a frequent visit to the bank.

Benefits
Standing Instruction are beneficial for
- Recurring Fixed payments/expenses
- Timely payments to avoid contractual penalties
- Enhance business credibility
- Simplify complex fund transfer to multiple accounts
- Business account requires dynamic consideration of interests or charges
- Open a Corporate account
- Find a branch near you
```

</details>

---

## 11. `q02` — fees

**Question:** cost of getting a card swipe machine for my store

**Answer:** *(the pipeline refused this question)*

> I don't have information on that on Nabil's website.

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The retrieved POS page confirms what the machine is used for but gives no machine purchase, rental, or setup price. Refusing to invent a cost is appropriate based on the supplied passages. |

<details><summary><b>Cited pages (0)</b> — this answer cited nothing, so every fact below is uncredited</summary>

</details>

<details><summary>Other passages retrieved, not cited (5)</summary>

**https://www.nabilbank.com/service/pos**  
*POS* · `service-pos#0`

```
Point Of Sale (POS)
Nabil (POS) Point-of-Sale machine enables business units to receive money from the customer in exchange for goods/services purchased through card swipe.

POS is one of the forms of digital payment which enables receiving money through card swipe in the machine.

The primary function of your point of sale system is to digitize and automate the card sale.

The merchant also is able to have a digital and physical record of the transactions for future reference.

Key Features
Enables Quick payment
Detail report of transactions are digitally stored
Easy to use
Accommodates payment through almost all cards
Accept international payment

Transactions can be done in absence of physical card as well
POS Merchant Manual
- Merchant Manual
```

**https://www.nabilbank.com/service/nabil-visa--international-prepaid-card**  
*Nabil Visa International Travel Card in Nepal - International Prepaid Travel Card* · `service-nabil-visa-international-prepaid-card#2`

```
Click Here To Learn More
Fees & Charges
Particulars | Charges
Subscription along with Annual Fee | USD 20.00
Recharge or Reload Fee | USD 10.00
Cash Advance Fee From Nabil ATM | Nil
Cash Advance Fee From Other ATMs | Minimum USD 5 or 1.5% whichever is higher
Balance Enquiry Fee From Other ATMs | USD 2.00 *
Exception Listing Fee (Stop, Unblock) | USD 5.00
Card Unblock Fee | Nil
PIN Re-issuance Fee | USD 5.00
Uncollected Re-PIN | USD 5.00
Card Re-issuance/ Replacement Fee | USD 10.00
Force PIN Activation | USD 10.00
Pre-Scheduled Renew & Renewal on Demand Fee | USD 10.00
Card Conversion Fee ** | USD 5.00
VIP Listing | USD 10.00
Cross Border Fee | USD 1% of txn amt
Nabil eSecure Registration Fee | USD 1.20
Nabil eSecure Re-registration Fee | USD 1.20
Nabil eSecure Annual Fee | USD 1.20
```

**https://www.nabilbank.com/service/nabil-icard**  
*Nabil  iCard* · `service-nabil-icard#0`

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

**https://www.nabilbank.com/service/nabil-visa--domestic-prepaid-card**  
*Nabil Visa - Domestic Prepaid Card* · `service-nabil-visa-domestic-prepaid-card#2`

```
Click Here To Learn More
Fees & Charges
Particulars | Charges
Subscription Fee | NPR 500.00
Annual Fee | Nil
Recharge or Reload Fee | NPR 50.00 per recharge per card
Cash Advance Fee From Nabil ATM | Nil
Cash Advance Fee From Other ATMs | NPR 50.00
Cash Advance Fee From Other ATMs (India, Bhutan) | NPR 250.00
Balance Enquiry Fee From Other ATMs | NPR 50.00 *
Decline Fee | NPR 100.00
Exception Listing Fee (Stop, Unblock) | NPR 300.00
Card Unblock Fee | Nil
PIN Re-issuance Fee | NPR 250.00
Uncollected Re-PIN | NPR 250.00
Card Re-issuance/Replacement Fee | NPR 500.00
Force PIN Activation | NPR 1000.00
Pre-Scheduled Renew & Renewal on Demand Fee | NPR 1000.00
VIP Listing | NPR 1000.00
Nabil eSecure Registration Fee | NPR 100.00
Nabil eSecure Annual Fee | NPR 100.00
```

**https://www.nabilbank.com/service/nabil-visa--domestic-prepaid-card**  
*Nabil Visa - Domestic Prepaid Card* · `service-nabil-visa-domestic-prepaid-card#3`

```
Click Here To Learn More
Fees & Charges
Particulars | Charges
Nabil eSecure Transactions Fee (Other than in Nepal) | Minimum NPR 50 or 0.5% whichever is higher
Retrieval Request/Request for Copy Fee | NPR 500.00 per transaction
Dispute Management Fee | NPR 500.00 per transaction
```

</details>

---

## 12. `q14` — process

**Question:** how to set up banking on viber

**Answer:**

> - Install the Viber app on your device if it is not already installed [4].  
> - Open Viber, go to **Public Accounts**, search for “Nabil Bank” and tap to subscribe to the bank’s public account [2].  
> - Start a one‑on‑one conversation by sending “Hi” or “Hello”; the interactive menu will appear [1].  
> - Tap **Register**, enter your registered mobile number, receive a 6‑digit token by SMS and send the token back to confirm registration; you can then use Viber Banking services [3].

| | |
|---|---|
| **Grade** | partial |
| **Reason** | The Viber setup and registration steps match the cited FAQs. However, the answer omits the prerequisite that the customer must already be registered for Nabil Mobile Banking and use the same mobile number for Viber. |

<details><summary><b>Cited pages (5)</b> — check every fact against these</summary>

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#46a37938-927c-42fc-9b83-7c97a3010acb`

```
Q: How do I use ViberBanking?
A: You will need to simply start a conversation with the bank’s Public Account to use the various services in Viber Banking? Start a one-on-one conversation with the Bank by sending a ‘Hi’ or ‘Hello’ message to the bank. You will promptly receive a response and the interactive menus will become available to you. Tap the corresponding menu buttons at the bottom to use Viber Banking.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#71b55cb8-4258-4974-92e5-83f71c0f282f`

```
Q: How do I get started using ViberBanking?
A: Start up the Viber app in your device and go to Public Accounts by tapping the icon. Tap the icon to search for the Bank’s Public Account by entering ‘Nabil Bank’ in the given space. The public account for the bank will be displayed. Tap the icon to subscribe to Nabil Bank’s public account. Once subscribed, the corresponding icon will change to icon and you will receive a welcome notification in-app.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#19241276-823b-4a6c-beff-c44ab0fb1e7d`

```
Q: How do I register for ViberBanking?
A: Select the Nabl Bank’s Public Account and start a conversation by tapping the icon. Next, send a ‘Hi’ or ‘Hello’ message to the bank through the chat interface to bring up the scrollable menu items. Tap the Register button to send the registration request to the bank. Enter your registered mobile number and send it when prompted. You will receive a 6-digit registration token as SMS to your mobile number. Send your 6-digit token when prompted. The bank will send you a message confirming that you were successfully registered. You will now be able to use the account related services through Viber Banking.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#fd842749-6db0-4983-b499-cd1246811f1c`

```
Q: How do I install ViberBanking?
A: You do not need to install Viber Banking separately, as it will be available in your Viber app. However, you may need to install the Viber app if not already installed on your device. You need to simply start up your regular Viber app and subscribe to our bank’s Public Account within the app to use the services.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#ee3dbf7d-261b-470e-a661-6a9f1f8292d3`

```
Q: Why cannot I register for ViberBanking?
A: You will have to be already subscribed to our Mobile Banking Service before you can register for Viber Banking. Please make sure you are registered with the same mobile number that you intend to use with Viber. You can always get in touch with us and register for Mobile Banking if you haven’t already done so.
```

</details>

<details><summary>Other passages retrieved, not cited (0)</summary>

</details>

---

## 13. `q25` — eligibility

**Question:** im not nepali can i still bank with nabil

**Answer:**

> Nabil’s regular deposit accounts such as the Sahuliyat Khata are only for Nepalese citizens who have never held a bank account before [2][3]. However, a non‑Nepali traveler can still obtain Nabil’s International Prepaid Travel Card without having a Nabil account; you just need to present the required KYC documents, passport, visa and a confirmed air ticket at any branch [1].

| | |
|---|---|
| **Grade** | wrong |
| **Reason** | The cited eligibility restriction applies specifically to Sahuliyat Khata. The answer generalizes this to Nabil's regular deposit accounts overall, which the cited passages do not establish. |

<details><summary><b>Cited pages (3)</b> — check every fact against these</summary>

**https://www.nabilbank.com/service/nabil-visa--international-prepaid-card**  
*Nabil Visa International Travel Card in Nepal - International Prepaid Travel Card* · `service-nabil-visa-international-prepaid-card#5`

```
air ticket, or NRB permit (as applicable).

No, you don't need to have an account with Nabil Bank to purchase Nabil International Prepaid Card.

You can just walk into any of our Nabil bank branches and purchase it over the counter on submission of relevant KYC documents, passport along with Visa, confirmed air ticket etc
Your International Prepaid Card is activated, however you need to change the PIN provided by the bank prior to your first transaction.

Please note that the PIN can be changed in Nabil Bank ATMs only.

Then you can use the card at any international location for making payments at POS terminals or to withdraw cash at ATMs.

No, International Prepaid Card is issued only to Travelers visiting countries other than India.

View More
```

**https://www.nabilbank.com/product/nabil-sahuliyat-khata**  
*Nabil Sahuliyat Khata - Open Your First Bank Account in Nepal Today.* · `product-nabil-sahuliyat-khata#1`

```
Nepalese citizens who have not maintained Bank Account previously with any Bank (A, B & C class) are eligible to be the part of this scheme.

Required Document
- Duly filled account opening form
- Citizenship/Passport
- Passport-sized photo
- National ID
```

**https://www.nabilbank.com/product/nabil-sahuliyat-khata**  
*Nabil Sahuliyat Khata - Open Your First Bank Account in Nepal Today.* · `product-nabil-sahuliyat-khata#0`

```
Nabil Sahuliyat Khata
What started out as a government initiative to open Bank accounts for all Nepalese has developed into a product that introduces the concept of Banking at the grassroot level. Nabil Sahuliyat Khata is carefully designed to encourage all citizens to open a bank account for higher savings and security of their earnings.

- Interest Rate
- Minimum Deposit: Rs. 100
- Interest Rate 2.75

Features
- Account Statement
- Cheque Book
- Balance Certificate
- Inward Remittance
- nBank (Mobile Banking): Free for first year
- nBank Web (Internet Banking): Free

Eligibility
- All individual Nepalese citizens who have not maintained Bank Account previously with any Bank (A, B & C class) are eligible to be the part of this scheme.
```

</details>

<details><summary>Other passages retrieved, not cited (2)</summary>

**https://www.nabilbank.com/faqs**  
*FAQ: Account Opening* · `faqs#1ac4ceb6-dd4f-4229-9914-206ae4ad9987`

```
Q: Can I withdraw funds from my Nabil account and remit abroad?
A: There will be no issue for withdrawal of funds from the account. While remitting funds to abroad we need to have permit from NRB, Central Bank of Nepal.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Account Opening* · `faqs#b7001d0a-ea9b-4223-8cdb-f4386c8d3c3e`

```
Q: Can I open a foreign currency account?
A: Nepalese citizen working in international organizations and/or a person having certification of foreign currency (FCY) earning are capable to maintain/open FCY account with Nabil Bank.
```

</details>

---

## 14. `q03` — fees

**Question:** does foneloan cost anything extra

**Answer:**

> Yes. When you use Nabil FoneLoan you must pay several charges: a processing fee, interest on the principal up to the maturity date, daily interest on any remaining balance after maturity until the loan is fully repaid, and late‑fee charges if the loan becomes overdue[5].

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The cited FoneLoan FAQ lists all four charges described: processing fee, interest until maturity, daily interest on the remaining payable amount after maturity, and late fees when overdue. |

<details><summary><b>Cited pages (5)</b> — check every fact against these</summary>

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#76bb726c-113c-4258-afa4-d6f594cbdcbd`

```
Q: Do I need to submit any document to avail Nabil FoneLoan Service?
A: No. If you already have a bank account in Nabil Bank, then you will not have to submit any additional document to avail Nabil FoneLoan Service. It’s a paper free lending service. However, if you don’t have a bank account in Nabil Bank or have dormant account, you will have to submit necessary documents to Bank for the same.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#f027ab51-0726-4c68-adf4-3a03a8e5cf4b`

```
Q: Nabil FoneLoan service sounds more or less similar to Credit Card Service. How is it different?
A: Instead of receiving physical card, customer gets virtual credit card in FoneLoan, hence it can be regarded as Virtual Credit Card service. However, there are some definite differences as mentioned below: Nabil FoneLoan is a completely contact less paper free banking service with Virtual Credit Card linked to loan. No need to visit the bank and submit salary certificate while availing physical Credit Card service. Credit Card allows you to conduct multiple transactions staying within the overall credit limit. Whereas Nabil FoneLoan doesn’t allow multiple loans, even if the total amount of the loans is within the applicable credit limit of the customer. Each Nabil FoneLoan first needs to be settled completely, then only the customer can apply for another Nabil FoneLoan.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#38e20238-9720-4e1a-889e-8d70aefd03df`

```
Q: What are the major benefits of Nabil FoneLoan to customer?
A: Contact Less Digital Lending Experience: Entire lending process happens through mobile banking; No bank visit, No paper work, no hassle of conventional credit application process. Instant (pre-approved) Loan: All process of loan application, approval and disbursement done instantly at real time, within few minutes. Collateral Free Loan: Lending based on analytical study of customer’s banking transactions, no collateral required. Micro Loans: Can apply even for small loan amounts, up to 1 lakh.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#b1ab81e4-74da-406d-a1b1-6b61f96801c2`

```
Q: Do I need to present my source of income or salary certificate to avail Nabil FoneLoan Service?
A: No. For Nabil FoneLoan, credit assessment of your account is done by Decision Analytics software, which studies the transaction history of your salary account. Hence, an additional document for source of income like salary certificate is not required.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#ed237d7d-dd62-470d-8902-6739001a8d04`

```
Q: What are the charges involved in availing Nabil FoneLoan Service?
A: To avail Nabil FoneLoan Service, customer will have to pay following charges to the bank: Processing fee Interest on principal till Maturity Date Daily Interest on Remaining Payable after Maturity Date till loan is settled in full Late fee charges in case of loan being overdue
```

</details>

<details><summary>Other passages retrieved, not cited (0)</summary>

</details>

---

## 15. `q22` — features

**Question:** whats the point of foneloan if i already carry a credit card

**Answer:**

> FoneLoan is a virtual‑credit‑card loan that gives you a quick, paper‑free micro‑loan instead of a revolving credit line. You apply through the Nabil SmartBank app, get instant pre‑approval and disbursement in minutes, need no salary certificate or bank visit, and can borrow small amounts (up to NPR 1 lakh [4] or NPR 2 lakh [5]) without collateral. Unlike a credit card, you cannot hold multiple loans at once – each loan must be fully repaid before you can apply for another [1][4][5].

| | |
|---|---|
| **Grade** | partial |
| **Reason** | The comparison of FoneLoan with a credit card is supported, including paper-free processing, no salary certificate or branch visit, collateral-free lending, and the one-loan-at-a-time rule. However, it presents both NPR 1 lakh and NPR 2 lakh as possible limits without resolving the conflicting maximums in the cited FAQ and service page. |

<details><summary><b>Cited pages (5)</b> — check every fact against these</summary>

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#f027ab51-0726-4c68-adf4-3a03a8e5cf4b`

```
Q: Nabil FoneLoan service sounds more or less similar to Credit Card Service. How is it different?
A: Instead of receiving physical card, customer gets virtual credit card in FoneLoan, hence it can be regarded as Virtual Credit Card service. However, there are some definite differences as mentioned below: Nabil FoneLoan is a completely contact less paper free banking service with Virtual Credit Card linked to loan. No need to visit the bank and submit salary certificate while availing physical Credit Card service. Credit Card allows you to conduct multiple transactions staying within the overall credit limit. Whereas Nabil FoneLoan doesn’t allow multiple loans, even if the total amount of the loans is within the applicable credit limit of the customer. Each Nabil FoneLoan first needs to be settled completely, then only the customer can apply for another Nabil FoneLoan.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#8a23eca9-09d3-4b05-bf38-ed1d39f554d8`

```
Q: What is Nabil FoneLoan?
A: Nabil FoneLoan is an innovative digital lending service introduced by Nabil Bank to provide small short term pre-approved loans to individual customers instantly, through bank’s mobile banking application. It’s a Virtual Credit Card Service. Customer need to use Nabil Bank’s mobile banking application “Nabil SmartBank” to register and apply for Nabil FoneLoan. Loan disbursement happens automatically after customer input digital CVV, agreed terms & conditions and the loan amount is deposited to customer’s account instantly thru virtual credit card, with whole process completed within few minutes.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#76bb726c-113c-4258-afa4-d6f594cbdcbd`

```
Q: Do I need to submit any document to avail Nabil FoneLoan Service?
A: No. If you already have a bank account in Nabil Bank, then you will not have to submit any additional document to avail Nabil FoneLoan Service. It’s a paper free lending service. However, if you don’t have a bank account in Nabil Bank or have dormant account, you will have to submit necessary documents to Bank for the same.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#38e20238-9720-4e1a-889e-8d70aefd03df`

```
Q: What are the major benefits of Nabil FoneLoan to customer?
A: Contact Less Digital Lending Experience: Entire lending process happens through mobile banking; No bank visit, No paper work, no hassle of conventional credit application process. Instant (pre-approved) Loan: All process of loan application, approval and disbursement done instantly at real time, within few minutes. Collateral Free Loan: Lending based on analytical study of customer’s banking transactions, no collateral required. Micro Loans: Can apply even for small loan amounts, up to 1 lakh.
```

**https://www.nabilbank.com/service/nabil-foneloan**  
*Nabil FoneLoan* · `service-nabil-foneloan#0`

```
Nabil FoneLoan
An innovative digital lending service that provides small short-term pre-approved loans instantly through the nBank app.

So, why wait to enjoy what you want when you can have it with Nabil Fone Loan
Benefits to Customer
- Contact-less Digital Lending Experience : Entire lending process happens through mobile banking; No bank visit, No paperwork, no hassle of conventional credit application process.
- Instant (pre-approved) Loan : All process of a loan application, approval and disbursement done instantly at real time, within few minutes.
- Collateral Free Loan : Lending based on analytical study of customer’s banking transactions, no collateral required.
- Micro Loans : Can apply even for small loan amounts up to NPR 2 lakh.
```

</details>

<details><summary>Other passages retrieved, not cited (0)</summary>

</details>

---

## 16. `q07` — fees

**Question:** do i pay anything to apply for the sse course

**Answer:**

> Yes. The partnering college charges an enrollment fee of NPR 1000 to join the Certificate Course[1].

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The cited FAQ directly states that the partnering college charges an enrollment fee of NPR 1,000 to join the Certificate Course. |

<details><summary><b>Cited pages (5)</b> — check every fact against these</summary>

**https://www.nabilbank.com/faqs**  
*FAQ: Nabil SSE* · `faqs#d6eafb47-db19-4125-a0d9-b7bd3f6b6197`

```
Q: Is there any application fee for the Certificate Course?
A: The partnering college charges an enrollment fee of NPR 1000 to join the certificate course.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Nabil SSE* · `faqs#351da980-1578-49d3-85a4-7f48bb7437d6`

```
Q: How do I apply for the Certificate Course?
A: To apply, you can contact a nearby partnering college and submit your application during the application period. If shortlisted, you will be invited for an interview. Upon selection, you can join the certificate course.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Nabil SSE* · `faqs#f835154d-6bd3-40f0-8f72-4e7cf543d3ac`

```
Q: Are there any other criteria to apply for Certificate Course?
A: Applicants should have identified a problem and have a reason, why they want to join the course The solution can be at an ideation stage, proof of concept, or even at market entry stage. Applicants must be willing to invest their time of 14 days over a course of 3 months.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Nabil SSE* · `faqs#3c44ec2f-2c0e-4ee6-9a75-c2d7ab6470ac`

```
Q: Who will be eligible to apply for Certificate Course of Nabil SSE?
A: Any Nepali between above 18 years, who wants to develop an entrepreneurial mindset and be introduced to the basics of running a social business, is eligible to apply for Certificate Course.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Nabil SSE* · `faqs#3a56f48a-23b7-4101-a3c1-489367106083`

```
Q: Are there any qualification criteria for the applicants to apply for Certificate Course?
A: The applicant must have a fundamental knowledge of English and Nepali to apply for the Certificate Course.
```

</details>

<details><summary>Other passages retrieved, not cited (0)</summary>

</details>

---

## 17. `q36` — fees

**Question:** if i repay my home loan early what do they charge

**Answer:**

> If you pay off a housing loan before the scheduled term, Nabil Bank applies a pre‑payment fee that depends on how long the loan has been outstanding:
>
> - **Within 2 years of disbursement:** 0.75 % of the amount you pre‑pay.  
> - **From 2 to 5 years of disbursement:** 0.375 % of the amount you pre‑pay.  
> - **After 5 years of disbursement:** 0.15 % of the amount you pre‑pay.  
>
> For a Fixed‑Interest‑Rate housing loan, the fee is 0.75 % of the prepaid amount regardless of the loan age[2].

| | |
|---|---|
| **Grade** | correct |
| **Reason** | All three time-based prepayment rates and the separate 0.75% fee for fixed-interest-rate loans match the cited Housing Loan fee schedule. |

<details><summary><b>Cited pages (3)</b> — check every fact against these</summary>

**https://www.nabilbank.com/product/housing-loan**  
*Housing Loan in Nepal - Best Home Loan in Nepal* · `product-housing-loan#6`

```
Fees & Charges
Particulars | Charges
From 2 to 5 years from the date of disbursement | 0.375% of prepaid amount
After 5 years from the date of disbursement | 0.15% of prepaid amount
CIC Charge | On Actual Basis
```

**https://www.nabilbank.com/product/housing-loan**  
*Housing Loan in Nepal - Best Home Loan in Nepal* · `product-housing-loan#5`

```
Fees & Charges
Particulars | Charges
Loan Administration Fee | 0.75% of the loan amount
Commitment Fee | 0.15% of the unutilized limit in case of construction of building
Prepayment Fee | Prepayment Time Period Rate of Prepayment Within 2 years from the date of disbursement 0.75% of the prepaid amount From 2 to 5 years from the date of disbursement 0.375% of prepaid amount After 5 years from the date of disbursement 0.15% of prepaid amount For Fixed Interest Rate Loans, Prepayment fee of 0.75% on prepaid amount shall be applicable. Note: The above rates are subject to change at the direction of the regulator
Prepayment Time Period | Rate of Prepayment
Within 2 years from the date of disbursement | 0.75% of the prepaid amount
```

**https://www.nabilbank.com/product/housing-loan**  
*Housing Loan in Nepal - Best Home Loan in Nepal* · `product-housing-loan#7`

```
All other charges as per directives issued by Nepal Rastra Bank.

Eligibility
The age of the applicant/co-applicant should be minimum of 18 years at the time of loan origination and the maximum age at the time of loan maturity can be 70 years
- All individuals having a sufficient level of income to repay EMIs
- Salaried individual - Should be in permanent service
- Self Employed individual - Business should be at least 2 years in commercial operation
- The plot should have at least 8 feet wide road with motorable access
- The plot should be free from Guthi and/or Mohi
- The plot should be far away from high tension line
- Third-party collateral is not acceptable
```

</details>

<details><summary>Other passages retrieved, not cited (2)</summary>

**https://www.nabilbank.com/product/mortgage-loan**  
*Mortgage Loan in Nepal - Loan Against Mortgage & Fixed Assets with Best Rates* · `product-mortgage-loan#4`

```
Fees & Charges
Particulars | Charges
Loan Administration Fee | 0.75% of the loan amount
Commitment Fee | 0.15% of the unutilized limit
Prepayment Fee | Prepayment Time Period Rate of Prepayment Within 2 years from the date of disbursement 0.75% of the prepaid amount From 2 to 5 years from the date of disbursement 0.375% of prepaid amount After 5 years from the date of disbursement 0.15% of prepaid amount Note: The above rates are subject to change at the direction of the regulator
Prepayment Time Period | Rate of Prepayment
Within 2 years from the date of disbursement | 0.75% of the prepaid amount
From 2 to 5 years from the date of disbursement | 0.375% of prepaid amount
After 5 years from the date of disbursement | 0.15% of prepaid amount
CIC Charge | On Actual Basis
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#a7507d07-3317-4af4-8706-fce718250180`

```
Q: What happens if the loan is overdue?
A: If the total payable amount (loan + interest) is not completely settled on the date of maturity, then amount remaining to be settled shall be considered overdue and will attract Daily Interest and late fees (per 30 late days) after maturity days. Any deposits made in the account after the maturity date will be automatically debited by the system, till the outstanding payable amount is fully settled. In-case of loan being in overdue status for extended period of time, the customer will be subject to bank’s recovery procedures and legal clauses applicable as per NRB regulations.
```

</details>

---

## 18. `q38` — fees

**Question:** what rate do savings accounts pay right now

**Answer:**

> - Nabil Bachat Yojana – 3.15 % interest [1]  
> - Nabil General Savings – 2.75 % interest [1]  
> - Nabil Premium Payroll Savings – 2.77 % interest [1][5]  
> - Nabil Shareholders Savings – 2.75 % interest [4]  
>
> The passages do not specify an interest rate for the Nabil NRN Savings account.

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The listed rates for Bachat Yojana, General Savings, Premium Payroll Savings, and Shareholders Savings match the cited pages. The supplied NRN Savings passage does not state a rate, so the qualification is appropriate. |

<details><summary><b>Cited pages (3)</b> — check every fact against these</summary>

**https://www.nabilbank.com/nabilbank/products/individual-deposits**  
*Individual Deposits* · `nabilbank-products-individual-deposits#7`

```
USD Special Savings Account is a savings product that targeted to individuals having FCY income source and are eligible for maintaining FCY accounts.

Learn More
Quick View
Learn More
Quick View
Nabil Bachat Yojana
Interest Rate
3.15
Your Hard-Earned money rightfully deserves to give you a higher return.

Learn More
Quick View
Learn More
Quick View
Nabil General Savings
Interest Rate
2.75
Nabil Bank offers right Savings account for everyone with mobile and internet banking.

Learn More
Quick View
Learn More
Quick View
Nabil Premium Payroll Savings
Interest Rate
2.77
As a working professional, you demand the very best of service for yourself – there are no compromises when it comes to quality.
```

**https://www.nabilbank.com/product/nabil-shareholders-savings**  
*Nabil Shareholders Savings - High-Interest Saving Account for Shareholders in Nepal* · `product-nabil-shareholders-savings#0`

```
Nabil Shareholders Savings
Our esteemed shareholders have earned the right to demand the absolute best from us and it is our duty to meet those expectations. Nabil shareholders savings account is thus designed as a interest bearing saving account scheme to attract shareholders of Nabil Bank Limited to open account and maintain balance with us.This account will provide the complete financial solution to the shareholders in an effective and efficient manner.

- Interest Rate
- Minimum Deposit: Nil
- Interest Rate 2.75
```

**https://www.nabilbank.com/product/nabil-premium-payroll-savings**  
*Nabil Premium Payroll Savings* · `product-nabil-premium-payroll-savings#0`

```
Nabil Premium Payroll Savings
As a working professional, you demand the very best of service for yourself – there are no compromises when it comes to quality. The Nabil Premium Payroll Savings Account is designed to provide you myriads of benefits and add-on features that depict your lifestyle.

- Interest Rate
- Minimum Deposit: Nil
- Interest Rate 2.77
```

</details>

<details><summary>Other passages retrieved, not cited (2)</summary>

**https://www.nabilbank.com/faqs**  
*FAQ: Account Opening* · `faqs#fe70474f-da5e-4cc6-81d2-c51bb1a246dd`

```
Q: Is there a minimum and maximum balance requirement?
A: You need to maintain minimum balance of Rs. 500/- at any point of time in both (Checking & Savings) accounts. However, if there is balance less than Rs. 15,000/- in savings account then no interest will be provided. Similarly, if there is a nil balance in the accounts for 3 months, we may close the account.
```

**https://www.nabilbank.com/product/nabil-nrn-savings-account**  
*Nabil NRN Saving Account - Bank Deposit Account for NRN* · `product-nabil-nrn-savings-account#0`

```
Nabil NRN Savings Account
NABIL NRN Savings account has been developed to facilitate the NRN toiling in the foreign land. With this, NRN'S can now directly deposit their valuable earning to their own saving/Fixed Deposit account. The main objective of this account is to bestow the NRN with the best return in their home nation.

- Interest Rate
- Minimum Deposit: USD 1000 or equivalent (except for interest credit account of TD or account opened only for the purpose of making payment via banking channels)
```

</details>

---

## 19. `q18` — eligibility

**Question:** am i qualified for foneloan how to check

**Answer:**

> Log in to the Nabil SmartBank mobile‑banking app. If you are eligible for Nabil FoneLoan, the FoneLoan icon will appear on the app’s landing page; you can then tap it to register and apply [1]. If the icon is not shown, you are not currently eligible. To see the icon you must first be a registered mobile‑banking customer and have the Nabil SmartBank app installed on your phone [2].

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The cited FAQs explain that eligible users see the FoneLoan icon on the SmartBank landing page and must be registered for mobile banking with the app installed. |

<details><summary><b>Cited pages (5)</b> — check every fact against these</summary>

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#b396b3f9-6fcf-4dcf-beda-817f31c05415`

```
Q: How will I know if I am eligible for Nabil FoneLoan?
A: First you need to log in to your NabilSmartBank (mobile banking application). In case you are eligible for Nabil FoneLoan service, FoneLoan icon will be visible on the landing page of your mobile banking application as shown in the picture below: Then you can click on the FoneLoan icon, register for Nabil FoneLoan Service and go ahead with applying for Nabil FoneLoan. Nabil SmartBank users who are not within the scope or are ineligible for Nabil FoneLoan will not have the FoneLoan Icon displayed on their app.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#6e2de4e9-65f7-43a7-b2d8-02997c97b212`

```
Q: Do I need to be a mobile banking customer to be able to use Nabil FoneLoan?
A: Yes. As Nabil FoneLoan is executed and delivered through mobile banking, you need to be registered for Nabil Bank’s mobile banking service and have Nabil Smart Bank application installed in your mobile phone. If you have a bank account but not registered for mobile banking service, then you will have to download the Nabil Bank’s mobile banking application “Nabil SmartBank” from Google Play Store or Apple App Store and self -register. You can also go to http://onelink.to/cxt9hv for download of the app. Then for Nabil FoneLoan service, you can simply click the FoneLoan icon displayed on the landing page of your mobile banking application and register by providing your email address and other details.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#b1ab81e4-74da-406d-a1b1-6b61f96801c2`

```
Q: Do I need to present my source of income or salary certificate to avail Nabil FoneLoan Service?
A: No. For Nabil FoneLoan, credit assessment of your account is done by Decision Analytics software, which studies the transaction history of your salary account. Hence, an additional document for source of income like salary certificate is not required.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Merchant Acquiring* · `faqs#c2aa2761-1789-4763-9d34-a93501978f82`

```
Q: How to check if a merchant has been registered already into QR?
A: PAN availability can be checked by simply going into login.fonepay.com. There Merchant shall click on “register”, and enter the PAN. If the PAN is available for use, further documents and information shall be requested. However, if the PAN is already registered, an error message shall pop up displaying that the PAN is unavailable for use.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#0cd89d1a-c482-4760-89ce-99e37452d36d`

```
Q: What happens if I have to leave the company I am working with and have Nabil FoneLoan outstanding in my name?
A: You will have to settle the due amount for any FoneLoan you may avail. Once you leave the company you are working with you will be ineligible to avail FoneLoan unless you join any other company and have salary account in Nabil (subject to eligibility performed from analytics software).
```

</details>

<details><summary>Other passages retrieved, not cited (0)</summary>

</details>

---

## 20. `q37` — fees

**Question:** setup charge on a car loan

**Answer:**

> The loan administration (setup) fee for an auto loan is 0.75 % of the loan amount, and a commitment fee of 0.15 % is applied to any un‑utilized limit [1]. Other charges, such as the CIC charge (on an actual‑basis) and any additional fees, follow the directives issued by Nepal Rastra Bank [2][5].

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The cited Auto Loan fee schedule supports the 0.75% administration fee, 0.15% commitment fee on the unutilized limit, CIC charge on an actual basis, and other charges under NRB directives. |

<details><summary><b>Cited pages (5)</b> — check every fact against these</summary>

**https://www.nabilbank.com/product/auto-loan**  
*Auto Loan in Nepal – Car & Vehicle Financing at Low Interest Rates* · `product-auto-loan#5`

```
Fees & Charges
Particulars | Charges
Loan Administration Fee | 0.75% of the loan amount
Commitment Fee | 0.15% of the unutilized limit
Prepayment Fee | Prepayment Time Period Rate of Prepayment Within 2 years from the date of disbursement 0.75% of the prepaid amount From 2 to 5 years from the date of disbursement 0.375% of prepaid amount After 5 years from the date of disbursement 0.15% of prepaid amount For Fixed Interest Rate Loans, Prepayment fee of 0.75% on prepaid amount shall be applicable. Note: The above rates are subject to change at the direction of the regulator
Prepayment Time Period | Rate of Prepayment
Within 2 years from the date of disbursement | 0.75% of the prepaid amount
From 2 to 5 years from the date of disbursement | 0.375% of prepaid amount
```

**https://www.nabilbank.com/product/auto-loan**  
*Auto Loan in Nepal – Car & Vehicle Financing at Low Interest Rates* · `product-auto-loan#6`

```
Fees & Charges
Particulars | Charges
After 5 years from the date of disbursement | 0.15% of prepaid amount
CIC Charge | On Actual Basis
```

**https://www.nabilbank.com/product/auto-loan**  
*Auto Loan in Nepal – Car & Vehicle Financing at Low Interest Rates* · `product-auto-loan#1`

```
owning a car doesn’t require years of planning and saving.

Just choose the best car for yourself and we will help you in making it your own.

Features
Attractive and Competitive
Interest Rate
Quick loan processing with simplified documentation
Flexible loan tenure of up to 7 years
Equated Monthly Installment (EMI) based loan
Interest is charged on the reduced principal outstanding
Personal counseling throughout the process
Customized and flexible financial solutions
Loan processing from wide range of branch networks
Preview of Loan
```

**https://www.nabilbank.com/product/auto-loan**  
*Auto Loan in Nepal – Car & Vehicle Financing at Low Interest Rates* · `product-auto-loan#4`

```
Terms & Conditions
- Equated Monthly Installment (EMI) of the borrower should not exceed 50% of the borrower’s Gross Income after deducting other loan obligations
- Disclosed income must be substantiated by the transaction volume of the Bank account along with tax paid receipts
- Two years experience in the field of commercial transport operation is mandatory (For both registered and unregistered transport operators)

Fees & Charges
```

**https://www.nabilbank.com/product/auto-loan**  
*Auto Loan in Nepal – Car & Vehicle Financing at Low Interest Rates* · `product-auto-loan#7`

```
All other charges as per directives issued by Nepal Rastra Bank.
Eligibility
The age of the applicant/co-applicant should be minimum of 21 years at the time of loan origination and the maximum age at the time of loan maturity can be 70 years.

- All individuals having a sufficient level of income to repay EMIs.
- Salaried individual - Should be in permanent service.
- Self Employed individual – Business should be at least 2 years in commercial operation.
- Registered and Unregistered transport operators-List of owned vehicles along with renewed blue book copies.
```

</details>

<details><summary>Other passages retrieved, not cited (0)</summary>

</details>

---

## 21. `q35` — process

**Question:** customer says payment went wrong how is it sorted out

**Answer:**

> If a payment problem is reported, the bank will open a dispute and aim to resolve it within 2‑3 working days, although the exact time depends on the details and any supporting documents or evidence provided by the merchant or customer [1].

| | |
|---|---|
| **Grade** | wrong |
| **Reason** | The cited passage supports a general 2–3 working-day dispute-resolution timeframe, depending on details and evidence. It does not say that the bank will open a dispute whenever a payment problem is reported, so that procedural claim is unsupported. |

<details><summary><b>Cited pages (1)</b> — check every fact against these</summary>

**https://www.nabilbank.com/service/nabil-qr-code**  
*Nabil QR* · `service-nabil-qr-code#2`

```
payment is done automatically to their bank account on daily basis.

Merchant can settle the payment manually as well which can be instant.

If the merchant have many outlets then merchant shall request Bank to register each outlet as sub-merchant by providing the name and phone number of the person at Point of sale.

It can generally take 2-3 working days for the dispute to be resolved, however, it also depends on details, supporting document/evidence bank receive from merchant/customer.

A merchant with all necessary required documents can be enrolled within the span of 2-3 working days.

With the use of the Fonepay merchant app/web portal, the merchant can track the payments on real time basis.

View More
```

</details>

<details><summary>Other passages retrieved, not cited (4)</summary>

**https://www.nabilbank.com/product/payments-for-convera**  
*Payments for Convera* · `product-payments-for-convera#5`

```
update the dashboard after payment is made. Customers can also find the information regarding the settlement time in the Payment Instruction quote.

At first the customers book the payment from convera and then generate payment instruction quote. After receiving payment instruction quote which is valid for 72 hours from the date of booking. Then, the customer shall:
- Visit the Nabil Bank branch (any branch)
- Deposit the NPR amount as stated in the Convera Payment Instruction into Convera’s NPR Account at Nabil Bank
- Provide all required documents
- Fill SWIFT request (Payment Order ) form
- Fill KYC form (If customer is non account holder)

View More
```

**https://www.nabilbank.com/faqs**  
*FAQ: Payments for Convera* · `faqs#fb253133-d08c-4ee1-ab60-90efc93e6676`

```
Q: How will the customer receive the information regarding successful payment?
A: After the payment is successfully transferred to the university, Convera shall send the confirmation email in the customer’s registered email address. The customer can also refer to Convera website wherein the customer can track the payment online. Contact (Convera): Customers can email at : sudentsupport@convera.com or visit https://students.convera.com/#!/landing to track your payment and other queries. Contact (Nabil Bank): Call +977 01 5971856, +977 01 5971858 (Remittance Department- Direct line) or Toll Free No: 16600190000 or +977 01 5970015 (NABIL Call Center) or email at rbc.mkt@nabilbank.com for any assistance or queries related to payments.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Merchant Acquiring* · `faqs#44a8e96d-a0f6-4b58-8ee6-8d1d6460ddea`

```
Q: What is the procedure for customers to pay to the merchants?
A: Visit the respective website Customer chooses their desired product/service Customer is re-directed into Nabil’s secure page for payment Customer inputs card details into the page OTP code is sent to customer’s registered mobile and email address to confirm the transaction After successful OTP is entered, the payment is successful
```

**https://www.nabilbank.com/faqs**  
*FAQ: Payments for Convera* · `faqs#c162dd7b-b9d4-4b73-b383-29c2741f1e78`

```
Q: What are the list of documents that the customer has to provide?
A: The list of documents which the customer has to provide are: Convera Payment Instructions (Valid) Student’s Offer Letter No Objection Certificate (NOC) – Both Bank Copy and Customer Copy In case of second payment ( if previously not sent from NABIL) – No objection letter to be obtained from the bank from where previous payment was processed (In place of NOC-bank copy) Student’s Valid Passport copy Student or family member’s PAN card (if payment amount > USD 5,000 or equivalent) If the student is already studying abroad, the following additional document is to be provided Copy of Student’s valid University ID (if student is already enrolled at school) Valid Visa of the student
```

</details>

---

## 22. `q11` — documents

**Question:** what do i need to bring for a gen n acount

**Answer:**

> - Application (account opening) form [1][5]  
> - Passport‑size photograph [1][5]  
> - Citizenship or passport [1][5]  
> - National ID card [5]  
> - Location map [1]  
> - Signature specimen [1]

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The listed documents are supported across the cited FAQ and product page: application form, photograph, citizenship/passport, location map, signature specimen, and National ID card. |

<details><summary><b>Cited pages (5)</b> — check every fact against these</summary>

**https://www.nabilbank.com/faqs**  
*FAQ: Deposits* · `faqs#2d00234d-5505-49c6-88a2-4ab794144b26`

```
Q: What are the documents required to open Nabil Gen-N account?
A: i. Application form ii. PP size Photograph iii. Citizenship/Passport iv. Location Map v. Signature Specimen
```

**https://www.nabilbank.com/faqs**  
*FAQ: Deposits* · `faqs#d0ec4752-0f65-4a1f-b133-c0e36cf27e90`

```
Q: How can I apply for a Nabil Gen-N Account?
A: You can apply for this account online or by visiting the nearest branch. Click here to open your account online now.
```

**https://www.nabilbank.com/product/nabil-gen-n-account**  
*Nabil Gen-N Savings Account* · `product-nabil-gen-n-account#0`

```
Nabil Gen-N Account
Nabil Gen-N is a digital savings deposit scheme designed for today’s generation.
This account is a perfect reflection of the New Generation's lifestyle who value the ease of banking and the speed of transactions to a greater extent.

- Interest Rate
- Minimum Deposit: Nil
- Interest Rate 2.75
```

**https://www.nabilbank.com/faqs**  
*FAQ: Deposits* · `faqs#6bebf79c-2283-4141-bd8b-b52d26733fcc`

```
Q: Who can open Nabil Gen-N Account?
A: Any Nepalese citizen 18 years and above can open an account under this scheme.
```

**https://www.nabilbank.com/product/nabil-gen-n-account**  
*Nabil Gen-N Savings Account* · `product-nabil-gen-n-account#2`

```
Nabil e-secure (e-commerce) re-registration
- Nabil Education Loan: Preferential Rate
- DMAT: Free for first year
- MeroShare: Free for first year

* No subscription fee for year 1, from next year onwards, cardholder has to spend minimum of NPR 100,000 (including purchases and e-commerce) to apply for waiver.

Targeted customers
- Nepalese Citizen 18 years and above

Required Document
- Duly filled account opening form
- Citizenship/Passport
- Passport size photograph
- National ID card

FAQs
Yes, e-secure facility under this scheme is free.

You can apply for this account online or by visiting the nearest branch.

Click
here
to open your account online now.
```

</details>

<details><summary>Other passages retrieved, not cited (0)</summary>

</details>

---

## 23. `q13` — features

**Question:** what things can i do on the smartbank app

**Answer:**

> - View account information for current, savings or fixed‑deposit accounts [1]  
> - Scan and pay using your QR code or share your QR to receive payments [1]  
> - Make intra‑bank and inter‑bank fund transfers [1]  
> - Top‑up NTC prepaid, postpaid, ADSL, CDMA, landline, Ncell prepaid, SmartCell, Dish Home and Sim TV accounts [1]  
> - Pay merchants for electricity, internet, TV, insurance, Khanepani, domestic airlines, bus tickets, capitals, movies, travel & tours, events, education fees [1]  
> - Pay utility bills, credit‑card bills, NT & Ncell postpaid, and recharge NTC, Ncell & SmartCell cards [1]  
> - Access your card details, view transaction history and activate/deactivate the card [1]  
> - Log in with biometrics (fingerprint or face recognition) [1]  
> - Reset forgotten password or PIN from the “Forgot Password” option [1]  
> - Locate ATMs and branches with route navigation [1]  
> - Check the latest foreign‑exchange rates and the bank’s stock‑market values [1]  
> - Note: your mobile service provider may apply data charges, which Nabil Bank does not control [1]

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The listed account, QR, transfer, top-up, bill-payment, card-management, biometric-login, password-reset, branch/ATM locator, and exchange-rate features are all present in the cited SmartBank FAQ. |

<details><summary><b>Cited pages (4)</b> — check every fact against these</summary>

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#929ff7ec-8ded-4878-af40-8a0123b86e9a`

```
Q: What are the Key Features of Nabil SmartBank?
A: With Nabil SmartBank application, you can access and manage your Nabil Bank account/cards to perform the following services: Easy Access of your Account Information (Be it Current, Savings or Fixed Deposit Accounts) Scan and Pay using your QR or share your QR to receive payments. Intra & Inter Bank Fund Transfer Top-up Facility: NTC Prepaid, Postpaid, ADSL, CDMA, Landline, Ncell Prepaid, SmartCell, Dish Home and Sim TV accounts. Merchant Payment: Electricity, Internet, TV, Insurance, Khanepani, Domestic Airlines, Bus Ticket, Capitals, Movies, Travels & Tours, Events, Education Fees. Utility Bill Payments: Credit Card Bill Payments, NT & Ncell Postpaid, Recharge Card of NTC, Ncell & SmartCell Easy Access of your Card with functionalities of transaction history, deactivation/activation Biometrics Login. Use your fingerprint/Face Recognition to login and make payments. Forgot Password: If you forget the password of the Nabil SmartBank account, you can easily reset the password and Pin from Forgot Password Option. ATMs and branches location with its route navigation. Access to latest foreign exchange rates issued by the bank and stock market value of the bank. Note: Your mobile service provider may apply data charges and Nabil Bank is not responsible for same
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#fc7ad7ce-966e-4e0a-bb27-1b115f2ef0f2`

```
Q: What is Nabil SmartBank?
A: Nabil SmartBank is Nabil's Official Mobile Banking App. It allows you an easy banking from your hand held devices, from anywhere anytime with wide range of features.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#6e2de4e9-65f7-43a7-b2d8-02997c97b212`

```
Q: Do I need to be a mobile banking customer to be able to use Nabil FoneLoan?
A: Yes. As Nabil FoneLoan is executed and delivered through mobile banking, you need to be registered for Nabil Bank’s mobile banking service and have Nabil Smart Bank application installed in your mobile phone. If you have a bank account but not registered for mobile banking service, then you will have to download the Nabil Bank’s mobile banking application “Nabil SmartBank” from Google Play Store or Apple App Store and self -register. You can also go to http://onelink.to/cxt9hv for download of the app. Then for Nabil FoneLoan service, you can simply click the FoneLoan icon displayed on the landing page of your mobile banking application and register by providing your email address and other details.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#b396b3f9-6fcf-4dcf-beda-817f31c05415`

```
Q: How will I know if I am eligible for Nabil FoneLoan?
A: First you need to log in to your NabilSmartBank (mobile banking application). In case you are eligible for Nabil FoneLoan service, FoneLoan icon will be visible on the landing page of your mobile banking application as shown in the picture below: Then you can click on the FoneLoan icon, register for Nabil FoneLoan Service and go ahead with applying for Nabil FoneLoan. Nabil SmartBank users who are not within the scope or are ineligible for Nabil FoneLoan will not have the FoneLoan Icon displayed on their app.
```

</details>

<details><summary>Other passages retrieved, not cited (1)</summary>

**https://www.nabilbank.com/individual**  
*Personal Banking Services | Accounts, Loans & More - For Individuals* · `individual#6`

```
necessity as the developing times have made us more mobile and there is nothing that surpasses the comfort and security of traveling in your own car.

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

</details>

---

## 24. `q16` — process

**Question:** my sending cap is small after verifying myself how to increase

**Answer:**

> To raise the transaction (sending) limit on a self‑verified account, open **Manage Account**, choose the **Update Limit** option, and then go to a Nabil branch with the downloaded form to complete the increase [1][3].

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The cited ConnectIPS page and FAQ explicitly direct customers to Manage Account > Update Limit and to visit a branch with the downloaded form. |

<details><summary><b>Cited pages (5)</b> — check every fact against these</summary>

**https://www.nabilbank.com/service/connect-ips**  
*Connect IPS* · `service-connect-ips#5`

```
‘self-verify account’ option to self-verify the linked account.

This option will enable you to conduct transaction without visit to Nabil braches.

To increase the transaction limit for a self-verified Nabil account, you will have to go to update limit option available inside manage account and visit bank along with downloaded form.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#9c34b1e8-cbd8-4372-bc77-37cc2b30de53`

```
Q: How do I self-verify my account?
A: To verify account, follow the mentioned procedures Step 1: Go to link bank account under Bank Account > Manage Account to link your account. Step 2: In pending bank accounts list, click on the pending bank account and go option of self-verify account. Step 3: Based on the input information and automated process for self-verification, an OTP will be sent to the verified mobile number and email address that is registered at Nabil. Step 4: After the successful verification of One Time Password, the status of the linked account will change as ‘AUTOACCEPTAPPROVAL’. Step 5: The system will then generate two micro-deposit amounts that will be credited on the customer’s linked bank account. Step 6: You will now have to check your account and input the two micro-deposit amounts. Once both micro-deposit amounts are verified, the linked account will be verified automatically and the status of the account will change as ‘ACCEPTED.’ Step 7: Now the linked Nabil account can be used for normal transaction up to the specified transaction limit.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#ed318a45-8851-4dae-bdb2-d39e21464fc4`

```
Q: I want to use full transaction limit in my self-verified account, what shall I do to get the full limit?
A: To increase the transaction limit for a self-verified Nabil account, you will have to go to update limit option available inside manage account and visit bank along with downloaded form.
```

**https://www.nabilbank.com/service/connect-ips**  
*Connect IPS* · `service-connect-ips#2`

```
bank's policy.

Once your Nabil account is enabled for this option, the ‘self-verify account’ option will appear in your pending bank account list.

To verify account, follow the mentioned procedures
Step 1: Go to link bank account under Bank Account > Manage Account to link your account.

Step 2: In pending bank accounts list, click on the pending bank account and go option of self-verify account.

Step 3: Based on the input information and automated process for self-verification, an OTP will be sent to the verified mobile number and email address that is registered at Nabil.

Step 4: After the successful verification of One Time Password, the status of the linked account will change as ‘AUTOACCEPTAPPROVAL’.
```

**https://www.nabilbank.com/service/connect-ips**  
*Connect IPS* · `service-connect-ips#4`

```
the account will change as ‘ACCEPTED.’
Step 7: Now the linked Nabil account can be used for normal transaction up to the specified transaction limit.

Step 1: Log-in to connectIPS with your username and password
Step 2: Select ‘Bank Account’ from Dashboard
Step 3: Select ‘Link Account’
Step 3: Fill your Nabil account details)
Step 4: Select ‘Send for Approval’
Step 5: Download the linked bank account form
You then need to carry the downloaded and duly signed linked bank account form to your branch for one-time verification and activation of Nabil account.

Alternatively, you can select ‘self-verify account’ option to self-verify the linked account.

This option will enable you to conduct transaction without visit to Nabil braches.
```

</details>

<details><summary>Other passages retrieved, not cited (0)</summary>

</details>

---

## 25. `q09` — documents

**Question:** what id do i need to bring to start a new acc

**Answer:** *(the pipeline refused this question)*

> I don't have information on that on Nabil's website.

| | |
|---|---|
| **Grade** | correct |
| **Reason** | None of the retrieved passages provides the ID requirement for opening a general new account. The refusal avoids inventing a document requirement. |

<details><summary><b>Cited pages (0)</b> — this answer cited nothing, so every fact below is uncredited</summary>

</details>

<details><summary>Other passages retrieved, not cited (5)</summary>

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#be66ff91-a620-4dd5-9490-d4ab1e3a5c6b`

```
Q: Does corporatePAY have a single user ID and password like Erstwhile NBBL Internet Banking and NabilNet Services?
A: No, corporatePAY requires at least three compulsory users: 1) Admin User 2) Approver 3) Initiator. However, the company can add approvers, initiators, and reporters as per their requirements.
```

**https://www.nabilbank.com/service/green-pin**  
*Green PIN* · `service-green-pin#0`

```
Green PIN
Nabil Green PIN, is an instant, secured, and paperless method of generating/regenerating Personal Identification Number (PIN) for cardholders through a wide NABIL ATM network.

This is a modern and seamless way to generate a new PIN or reset PIN without a bank counter visit.

This Self-Service functionality eliminates the need for tamper-proof envelopes and other paper documentation offering an eco-friendly solution.

The digital initiative by Nabil Bank is not only convenient but contributes to environmental protection
Process for Nabil Green PIN Generation
The process is applicable for new PIN generation after a new Nabil Card is received or for resetting the existing PIN.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#19241276-823b-4a6c-beff-c44ab0fb1e7d`

```
Q: How do I register for ViberBanking?
A: Select the Nabl Bank’s Public Account and start a conversation by tapping the icon. Next, send a ‘Hi’ or ‘Hello’ message to the bank through the chat interface to bring up the scrollable menu items. Tap the Register button to send the registration request to the bank. Enter your registered mobile number and send it when prompted. You will receive a 6-digit registration token as SMS to your mobile number. Send your 6-digit token when prompted. The bank will send you a message confirming that you were successfully registered. You will now be able to use the account related services through Viber Banking.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Account Opening* · `faqs#b98dfcf8-5dd8-4c31-ae1f-5b2365eb8eba`

```
Q: What can I expect after completing the online opening process?
A: Once you have submitted your information online and have received notice that your account application has been acknowledged, it will take one/two business day to process your new account. If we have any questions during that time, we will contact you by phone or e-mail you have provided. You need to provide or come up with all the required documents as specified in point no. 12.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#5e8e5cf8-0a91-4716-9f94-1117017fa30c`

```
Q: Can I add multiple accounts in corporatePAY with different CUST ID?
A: Yes, you can link multiple accounts with different CUST IDs in corporatePAY, but the accounts must have the same PAN Number.
```

</details>

---
