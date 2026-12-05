# Hand-grading sheet v2

25 answers from the current pipeline — `ollama:qwen2.5:7b`, `rerank_b` retrieval, 767-chunk index. The same 25 questions as the first round, in a different order.

Fill in **Grade** and **Reason** for each item. Nothing here shows the previous grades, the previous answers, or any machine grading.

## Rubric

- **correct** — every fact is supported by the cited page AND no condition that changes what the customer should do is missing
- **partial** — facts supported, but a relevant condition/option is missing or merged
- **wrong** — any unsupported fact, wrong number, or a wrong refusal

Each item gives the answer, then the full text of every page it cited. Passages that were retrieved but *not* cited follow in a separate block, so an unsupported-looking fact can be traced to a passage the answer failed to credit.

---

## 1. `q17` — features

**Question:** how much can foneloan give me and for how many months

**Answer:**

> The loan amount range for Nabil FoneLoan is up to NPR 1, 00,000, and the loan tenure is from 1 day to 30 days [https://www.nabilbank.com/faqs].

| | |
|---|---|
| **Grade** | partial |
| **Reason** | The maximum is NPR 1 lakh and the tenure is 1–30 days, but the answer omits that each eligible customer receives an individually determined loan limit based on the bank’s eligibility assessment. |

<details><summary><b>Cited pages (4)</b> — check every fact against these</summary>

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

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#0cd89d1a-c482-4760-89ce-99e37452d36d`

```
Q: What happens if I have to leave the company I am working with and have Nabil FoneLoan outstanding in my name?
A: You will have to settle the due amount for any FoneLoan you may avail. Once you leave the company you are working with you will be ineligible to avail FoneLoan unless you join any other company and have salary account in Nabil (subject to eligibility performed from analytics software).
```

</details>

<details><summary>Other passages retrieved, not cited (1)</summary>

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

---

## 2. `q36` — fees

**Question:** if i repay my home loan early what do they charge

**Answer:**

> If you repay your home loan early, Nabil Bank charges a prepayment fee. The fee varies based on the time period from the date of disbursement:
>
> - Within 2 years: 0.75% of the prepaid amount
> - From 2 to 5 years: 0.375% of the prepaid amount
> - After 5 years: 0.15% of the prepaid amount
>
> This information is sourced from [https://www.nabilbank.com/product/housing-loan] for the housing loan and [https://www.nabilbank.com/product/mortgage-loan] for the mortgage loan, as the passages do not specify which type of loan is being referred to.

| | |
|---|---|
| **Grade** | partial |
| **Reason** | The time-based prepayment rates are correct, but the answer omits the separate 0.75% fee that applies to fixed-interest-rate home loans. |

<details><summary><b>Cited pages (4)</b> — check every fact against these</summary>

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

Eligibility The age of the applicant/co-applicant should be minimum of 18 years at the time of loan origination and the maximum age at the time of loan maturity can be 70 years - All individuals having a sufficient level of income to repay EMIs - Salaried individual - Should be in permanent service - Self Employed individual - Business should be at least 2 years in commercial operation - The plot should have at least 8 feet wide road with motorable access - The plot should be free from Guthi and/or Mohi - The plot should be far away from high tension line - Third-party collateral is not acceptable Required Document Identification - Photograph
```

**https://www.nabilbank.com/product/mortgage-loan**  
*Mortgage Loan in Nepal - Loan Against Mortgage & Fixed Assets with Best Rates* · `product-mortgage-loan#5`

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

</details>

<details><summary>Other passages retrieved, not cited (1)</summary>

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#a7507d07-3317-4af4-8706-fce718250180`

```
Q: What happens if the loan is overdue?
A: If the total payable amount (loan + interest) is not completely settled on the date of maturity, then amount remaining to be settled shall be considered overdue and will attract Daily Interest and late fees (per 30 late days) after maturity days. Any deposits made in the account after the maturity date will be automatically debited by the system, till the outstanding payable amount is fully settled. In-case of loan being in overdue status for extended period of time, the customer will be subject to bank’s recovery procedures and legal clauses applicable as per NRB regulations.
```

</details>

---

## 3. `q09` — documents

**Question:** what id do i need to bring to start a new acc

**Answer:** *(the pipeline refused this question)*

> I don't have information on that on Nabil's website.

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The cited passages do not specify which exact ID is required. Avoiding an unsupported document requirement is appropriate. |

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

**https://www.nabilbank.com/product/-nabilnet-internet-banking**  
*NabilNet Internet Banking* · `product-nabilnet-internet-banking#3`

```
address and mobile number are correct then please register for MobiToken; else please visit your nearest branch to update or change your details.

Steps for Registration - Login to “NabilNet” with your User ID & Login Password - Select “MobiToken” - Click on “MobiToken Registration” button - Select “SMS/Email Based” or “Device Based” authentication mode - Click on “Submit” - Click on “I Agree” to accept Terms and Conditions - Enter “User ID” and “Transaction Password” and Click “Ok” - Upon selection of SMS/Email based, you will be successfully registered after completing above steps - If your selection is Device Based, you need to follow the additional steps mentioned below - Click on “Generate Activation Code” - The system will deliver the activation code to your registered Email ID
```

</details>

---

## 4. `q07` — fees

**Question:** do i pay anything to apply for the sse course

**Answer:**

> No, there is no application fee for applying for the Certificate Course. However, there is an enrollment fee of NPR 1000 that you need to pay to join the certificate course, which is charged by the partnering college. [https://www.nabilbank.com/faqs]

| | |
|---|---|
| **Grade** | correct |
| **Reason** | It correctly distinguishes the course application fee from the NPR 1,000 enrollment fee charged by the partner college. |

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

## 5. `q15` — process

**Question:** steps to confirm my own acount in the app

**Answer:**

> To self-verify your account in the app, follow these steps:
>
> 1. Go to the "link bank account" under "Bank Account > Manage Account" to link your account.
> 2. In the pending bank accounts list, click on the pending bank account and go to the "self-verify account" option.
> 3. Based on the input information and automated process for self-verification, an OTP will be sent to the verified mobile number and email address that is registered at Nabil.
> 4. After the successful verification of the One Time Password, the status of the linked account will change as ‘AUTOACCEPTAPPROVAL’.
> 5. The system will then generate two micro-deposit amounts that will be credited on the customer’s linked bank account.
> 6. You will now have to check your account and input the two micro-deposit amounts. Once both micro-deposit amounts are verified, the linked account will be verified automatically and the status of the account will change as ‘ACCEPTED.’
> 7. Now the linked Nabil account can be used for normal transactions up to the specified transaction limit.
>
> For further details, you can refer to the FAQ section on digital solutions [https://www.nabilbank.com/faqs].

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The self-verification instructions match the steps in the cited account-verification FAQ. |

<details><summary><b>Cited pages (1)</b> — check every fact against these</summary>

**https://www.nabilbank.com/faqs**  
*FAQ: Digital Solutions* · `faqs#9c34b1e8-cbd8-4372-bc77-37cc2b30de53`

```
Q: How do I self-verify my account?
A: To verify account, follow the mentioned procedures Step 1: Go to link bank account under Bank Account > Manage Account to link your account. Step 2: In pending bank accounts list, click on the pending bank account and go option of self-verify account. Step 3: Based on the input information and automated process for self-verification, an OTP will be sent to the verified mobile number and email address that is registered at Nabil. Step 4: After the successful verification of One Time Password, the status of the linked account will change as ‘AUTOACCEPTAPPROVAL’. Step 5: The system will then generate two micro-deposit amounts that will be credited on the customer’s linked bank account. Step 6: You will now have to check your account and input the two micro-deposit amounts. Once both micro-deposit amounts are verified, the linked account will be verified automatically and the status of the account will change as ‘ACCEPTED.’ Step 7: Now the linked Nabil account can be used for normal transaction up to the specified transaction limit.
```

</details>

<details><summary>Other passages retrieved, not cited (4)</summary>

**https://www.nabilbank.com/service/connect-ips**  
*Connect IPS* · `service-connect-ips#3`

```
Manage Account to link your account.

Step 2: In pending bank accounts list, click on the pending bank account and go option of self-verify account.

Step 3: Based on the input information and automated process for self-verification, an OTP will be sent to the verified mobile number and email address that is registered at Nabil.

Step 4: After the successful verification of One Time Password, the status of the linked account will change as ‘AUTOACCEPTAPPROVAL’.

Step 5: The system will then generate two micro-deposit amounts that will be credited on the customer’s linked bank account.

Step 6: You will now have to check your account and input the two micro-deposit amounts.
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

**https://www.nabilbank.com/service/connect-ips**  
*Connect IPS* · `service-connect-ips#2`

```
user creation is displayed every time on the login page
FAQs
This feature allows you to self-verify your linked Nabil Bank accounts in Connect IPS.

Please note that there is a transaction limit of NPR 5,00,000 for self-verified accounts, which is subject to change according to the bank's policy.

Once your Nabil account is enabled for this option, the ‘self-verify account’ option will appear in your pending bank account list.

To verify account, follow the mentioned procedures
Step 1: Go to link bank account under Bank Account > Manage Account to link your account.

Step 2: In pending bank accounts list, click on the pending bank account and go option of self-verify account.
```

**https://www.nabilbank.com/product/-nabilnet-internet-banking**  
*NabilNet Internet Banking* · `product-nabilnet-internet-banking#4`

```
the additional steps mentioned below - Click on “Generate Activation Code” - The system will deliver the activation code to your registered Email ID

and Mobile Number - Click on “Download MobiToken App” and input 5 digits activation code received in your Email ID and Mobile Number - Select your “Device Type” (J2ME, BlackBerry & Android) you want to install the app on - Click on “Submit” - Create your “MPIN” & Re-enter it - Click on “Submit” and it will navigate you (User) to download application - Click on “Download and Acknowledge Button” - Click on “Ok” to download application in the desired location - Once downloaded, you can install the same in your mobile too Mobitoken User Manaul Click here to download NABIL 2FA MobiToken User Manual Secured Banking Tips At Nabil Bank, it is our
```

</details>

---

## 6. `q25` — eligibility

**Question:** im not nepali can i still bank with nabil

**Answer:**

> No, Nabil Sahuliyat Khata is specifically designed for Nepalese citizens who have not maintained a bank account previously with any bank in Nepal. If you are not a Nepalese citizen, you would need to explore other banking options available for non-residents, such as the Nabil Visa International Travel Card, which does not require having an account with Nabil Bank to purchase it. [source: https://www.nabilbank.com/service/nabil-visa--international-prepaid-card]

| | |
|---|---|
| **Grade** | wrong |
| **Reason** | The answer incorrectly generalizes a restriction for Sahuliyat Khata to all Nabil banking services. The cited passage does not say non-Nepalese people cannot bank with Nabil. |

<details><summary><b>Cited pages (1)</b> — check every fact against these</summary>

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

</details>

<details><summary>Other passages retrieved, not cited (4)</summary>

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
What started out as a government initiative to open Bank accounts for all Nepalese has developed into a product that introduces the concept of Banking at the grassroot level.

Nabil Sahuliyat Khata is carefully designed to encourage all citizens to open a bank account for higher savings and security of their earnings.

- Interest Rate
- Minimum Deposit: Rs.

100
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

## 7. `q40` — process

**Question:** what time do branches shut on weekdays

**Answer:**

> On weekdays, branches shut at 4:00 PM. This is the standard closing time for most branches from Monday to Friday [source: passage 3]. However, some branches offer extended banking service from 4:30 PM to 5:30 PM on weekdays for Evening Counter/Extended Banking Service [source: passage 1].

| | |
|---|---|
| **Grade** | correct |
| **Reason** | It gives the standard weekday branch closing time of 4 PM and accounts for branches with extended hours. |

<details><summary><b>Cited pages (0)</b> — this answer cited nothing, so every fact below is uncredited</summary>

</details>

<details><summary>Other passages retrieved, not cited (5)</summary>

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

## 8. `q02` — fees

**Question:** cost of getting a card swipe machine for my store

**Answer:** *(the pipeline refused this question)*

> I don't have information on that on Nabil's website.

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The cited POS information confirms the service but provides no machine price or charge. The answer appropriately avoids inventing a cost. |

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

## 9. `q05` — fees

**Question:** do i need to keep money sitting in the account at all times

**Answer:**

> To maintain insurance facilities, you need to keep a minimum balance of Rs. 15,000/- in your savings account at any point of time. If the balance falls below Rs. 15,000/- for three consecutive months, the account may be closed. There is no minimum balance requirement to operate the account, though.
>
> For more details, you can refer to [https://www.nabilbank.com/faqs].

| | |
|---|---|
| **Grade** | wrong |
| **Reason** | The answer confuses the minimum-balance/interest rules with a separate requirement. The FAQ states Rs. 500 minimum balance, no savings interest below Rs. 15,000, and possible closure after three months at nil balance. |

<details><summary><b>Cited pages (4)</b> — check every fact against these</summary>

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

**https://www.nabilbank.com/faqs**  
*FAQ: Deposits* · `faqs#009c21e7-366a-4b46-879b-d976c48c60e4`

```
Q: Is there a minimum balance requirement?
A: There is no minimum balance requirement for account operation. However, to avail insurance facilities you have to maintain a minimum balance as follows:
```

</details>

<details><summary>Other passages retrieved, not cited (1)</summary>

**https://www.nabilbank.com/product/domestic-remittance**  
*Domestic Remittance* · `product-domestic-remittance#2`

```
code to the receiver to receive the money You can easily send money even if you do not have an account with any banks or financial institutions.

Steps to Receive Money (Receiver)
- Fill up an application form to "Receive Money"
- Provide details to receive money that includes Receiver's Name & Address, Communication Details, Sender's Name & Address, and Amount to be received
- Fill up the 10-digit secret code provided by the sender for payment verification
- Submit identification document (Citizenship, Passport, Driving License, or any valid Government ID)
You can easily receive money even if you do not have an account with any banks or financial institutions.

If you are Nabil Bank’s account holder, you can also deposit the received money in your account.
```

</details>

---

## 10. `q01` — fees

**Question:** how much do i pay to put a nabil qr at my shop

**Answer:**

> To enroll in Nabil QR merchantship, you need to pay a registration fee of NPR 200. There are no transaction fees for the registration, but there are charges for card transactions, which vary based on the card type. For more details on those charges, you can refer to the information provided for Nabil POS merchantship [https://www.nabilbank.com/faqs].

| | |
|---|---|
| **Grade** | partial |
| **Reason** | The NPR 200 QR registration fee is supported, but the answer mixes it with separate POS card-transaction charges that do not answer the QR setup-cost question. |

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

## 11. `q13` — features

**Question:** what things can i do on the smartbank app

**Answer:**

> On the Nabil SmartBank app, you can perform the following services:
>
> - Access and manage your Nabil Bank account/cards
> - View account information (current, savings, fixed deposit)
> - Scan and pay using QR or share your QR to receive payments
> - Perform intra and inter bank fund transfers
> - Top-up various services like NTC Prepaid, Postpaid, ADSL, CDMA, Landline, Ncell Prepaid, SmartCell, Dish Home, and Sim TV accounts
> - Make merchant payments for electricity, internet, TV, insurance, Khanepani, domestic airlines, bus tickets, capitals, movies, travels & tours, events, and education fees
> - Pay utility bills including credit card bills, NT & Ncell Postpaid, and recharge cards of NTC, Ncell, and SmartCell
> - Access transaction history, deactivate/reactivate your card
> - Use biometric login with fingerprint/face recognition
> - Reset your password if forgotten
> - Find the location of ATMs and branches with route navigation
> - Access foreign exchange rates and stock market values of the bank [https://www.nabilbank.com/faqs]

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The listed SmartBank features are supported by the cited FAQ. |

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

## 12. `q18` — eligibility

**Question:** am i qualified for foneloan how to check

**Answer:**

> To check if you are eligible for Nabil FoneLoan, you need to log in to your NabilSmartBank (mobile banking application). If you are eligible, the FoneLoan icon will be visible on the landing page of your mobile banking application. Clicking on the FoneLoan icon will allow you to register for the service and apply for Nabil FoneLoan. If you are not registered for mobile banking, you can download the Nabil SmartBank app from Google Play Store or Apple App Store and self-register [source: https://www.nabilbank.com/faqs].

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The answer correctly explains that the FoneLoan option is visible to eligible customers and that registration is done through the app. |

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

## 13. `q35` — process

**Question:** customer says payment went wrong how is it sorted out

**Answer:**

> If a payment goes wrong, it depends on the specific issue. For disputes, it generally takes 2-3 working days for the dispute to be resolved, but this can vary based on the details and supporting documents provided by the merchant or customer [https://www.nabilbank.com/service/nabil-qr]. For more detailed guidance, you can contact Nabil Bank's Remittance Department directly or use the NABIL Call Center [https://www.nabilbank.com/faqs].

| | |
|---|---|
| **Grade** | partial |
| **Reason** | The 2–3 working-day dispute-resolution detail appears in a retrieved but uncited QR passage; the cited contact details relate to Convera payments, not general payment disputes. |

<details><summary><b>Cited pages (3)</b> — check every fact against these</summary>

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

**https://www.nabilbank.com/product/payments-for-convera**  
*Payments for Convera* · `product-payments-for-convera#4`

```
working day to Convera.

- No transaction shall be done on holidays but customers can still send money to Convera’s NPR account through RTGS or IPS.

The process of final settlement to the university shall be done by Convera itself and it takes them a maximum of 72 hours (maximum filter) to update the dashboard after payment is made.

Customers can also find the information regarding the settlement time in the Payment Instruction quote.

At first the customers book the payment from convera and then generate payment instruction quote.

After receiving payment instruction quote which is valid for 72 hours from the date of booking.
```

</details>

---

## 14. `q16` — process

**Question:** my sending cap is small after verifying myself how to increase

**Answer:**

> To increase the transaction limit for your self-verified Nabil account, you will need to visit a Nabil branch along with the downloaded form and update the limit through the "update limit" option available inside the manage account section. [https://www.nabilbank.com/service/connect-ips]

| | |
|---|---|
| **Grade** | correct |
| **Reason** | It correctly describes the option to update the self-verification limit and the requirement to visit a branch with the downloaded form. |

<details><summary><b>Cited pages (3)</b> — check every fact against these</summary>

**https://www.nabilbank.com/service/connect-ips**  
*Connect IPS* · `service-connect-ips#6`

```
‘self-verify account’ option to self-verify the linked account.

This option will enable you to conduct transaction without visit to Nabil braches.

To increase the transaction limit for a self-verified Nabil account, you will have to go to update limit option available inside manage account and visit bank along with downloaded form.
```

**https://www.nabilbank.com/service/connect-ips**  
*Connect IPS* · `service-connect-ips#3`

```
Manage Account to link your account.

Step 2: In pending bank accounts list, click on the pending bank account and go option of self-verify account.

Step 3: Based on the input information and automated process for self-verification, an OTP will be sent to the verified mobile number and email address that is registered at Nabil.

Step 4: After the successful verification of One Time Password, the status of the linked account will change as ‘AUTOACCEPTAPPROVAL’.

Step 5: The system will then generate two micro-deposit amounts that will be credited on the customer’s linked bank account.

Step 6: You will now have to check your account and input the two micro-deposit amounts.
```

**https://www.nabilbank.com/service/connect-ips**  
*Connect IPS* · `service-connect-ips#2`

```
user creation is displayed every time on the login page
FAQs
This feature allows you to self-verify your linked Nabil Bank accounts in Connect IPS.

Please note that there is a transaction limit of NPR 5,00,000 for self-verified accounts, which is subject to change according to the bank's policy.

Once your Nabil account is enabled for this option, the ‘self-verify account’ option will appear in your pending bank account list.

To verify account, follow the mentioned procedures
Step 1: Go to link bank account under Bank Account > Manage Account to link your account.

Step 2: In pending bank accounts list, click on the pending bank account and go option of self-verify account.
```

</details>

<details><summary>Other passages retrieved, not cited (2)</summary>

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

</details>

---

## 15. `q37` — fees

**Question:** setup charge on a car loan

**Answer:**

> The loan administration fee, which can be considered a setup charge, is 0.75% of the loan amount. This fee is applicable regardless of the prepayment period. [https://www.nabilbank.com/product/auto-loan]

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The stated 0.75% loan administration fee matches the cited car-loan information. |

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

## 16. `q03` — fees

**Question:** does foneloan cost anything extra

**Answer:**

> Yes, there are charges involved in availing Nabil FoneLoan Service. These include:
>
> - Processing fee
> - Interest on principal till Maturity Date
> - Daily Interest on Remaining Payable after Maturity Date till loan is settled in full
> - Late fee charges in case of loan being overdue [https://www.nabilbank.com/faqs]

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The four additional FoneLoan charges listed in the answer match the cited FAQ. |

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

## 17. `q06` — fees

**Question:** when does interest get added to my savings

**Answer:**

> Interest will begin accruing once your savings account is open, active, and funded with the required amount. [https://www.nabilbank.com/faqs] The exact amount needed is not specified in the passage, but you need to maintain a minimum balance of Rs. 500/-. If the balance falls below Rs. 15,000/-, no interest will be provided, and if the balance is nil for 3 months, the account may be closed. [https://www.nabilbank.com/faqs]

| | |
|---|---|
| **Grade** | correct |
| **Reason** | It accurately states the account funding and minimum-balance conditions, the Rs. 15,000 interest threshold, and the possible closure after three months with a nil balance. |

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

**https://www.nabilbank.com/product/nabil-student-savings**  
*Nabil Student Savings* · `product-nabil-student-savings#0`

```
Nabil Student Savings
Learn to manage your finances with Nabil Student Savings Account and inculcate the invaluable habit of saving as you step out of your classroom and into the world. With features specifically designed for the inspired students of today, Nabil Student Savings helps you pave the way for a brighter education.
- Interest Rate: 1.51%
- Minimum Deposit: Nil
- Interest Rate 3.01
```

</details>

---

## 18. `q19` — eligibility

**Question:** is any security needed for foneloan

**Answer:**

> No, any security is not needed for Nabil FoneLoan service. According to passage 4 [https://www.nabilbank.com/faqs], "Nabil FoneLoan is a collateral free loan."

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The cited FoneLoan FAQ confirms that the loan is collateral-free. |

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

## 19. `q14` — process

**Question:** how to set up banking on viber

**Answer:**

> To set up banking on Viber, you need to follow these steps:
>
> 1. Ensure you have the Viber app installed on your device. If not, download and install it from the app store.
> 2. Open the Viber app and go to Public Accounts.
> 3. Search for Nabil Bank by entering 'Nabil Bank' in the search space.
> 4. Subscribe to Nabil Bank’s public account. Once subscribed, you will be able to start a conversation with the bank.
> 5. Send a 'Hi' or 'Hello' message to the bank to bring up the interactive menus.
> 6. Tap the Register button to send a registration request. Enter your registered mobile number and send it when prompted.
> 7. You will receive a 6-digit registration token via SMS. Send this token to complete the registration process.
> 8. After registration, you will be able to use the account-related services through Viber Banking.
>
> If you are unable to register, ensure you are already subscribed to Nabil Bank's Mobile Banking Service and are using the same mobile number for both services. If you need assistance, contact Nabil Bank to register for Mobile Banking. [https://www.nabilbank.com/faqs]

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The Viber Banking setup steps and the requirement to use the same mobile number as mobile banking match the cited instructions. |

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

## 20. `q42` — process

**Question:** forgot my card pin how to make a new one at the atm

**Answer:**

> To generate a new PIN at an ATM, follow these steps:
>
> 1. Insert the card in NABIL Bank ATM.
> 2. Select your preferred language.
> 3. Use the "Generate OTP for PIN" option.
> 4. The ATM will push back your ATM card.
> 5. Receive the OTP in your registered mobile number and re-insert your card into the ATM.
> 6. Re-select your preferred language.
> 7. Enter the OTP in the "Enter OTP to change your PIN" option.
> 8. Set/Reset the desired PIN and confirm.
> 9. Remove the card after the PIN change is successful.
>
> For detailed instructions, refer to [https://www.nabilbank.com/service/green-pin].

| | |
|---|---|
| **Grade** | correct |
| **Reason** | All nine Green PIN steps for resetting the card PIN at an ATM match the cited instructions. |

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
*Nabil Visa International Debit Card - Best International Debit Card* · `service-nabil-visa-international-debit-card#1`

```
can also make Online transaction in globally excluding India through this card.

Features
Accessibility
- Valid Worldwide excluding India.

- Validity of 4 Years
- Widely Accepted in ATM, POS & Ecom transaction which accepts VISA Brand Card
Technology
- Eco-Friendly Green PIN, Paperless PIN Generation through Nabil ATM
- Easy Tap & Pay contactless technology that doesn’t require PIN verification for the transaction *
- Real-time access to card transaction, status, pin refresh with Nabil SmartBank
Security
- Enhanced Security while shopping online with on the go e-secure Digital security system.

- Secure Chip card with Primary method of PIN verification for ATM & POS.

- Real Time Card Deactivation/Activation & transaction history through Nabil SmartBank.
```

**https://www.nabilbank.com/faqs**  
*FAQ: Deposits* · `faqs#cceaddca-3d6b-4cb3-a251-2c155a9ad240`

```
Q: What is Nabil e-secure?
A: e- Secure is a service from NABIL Bank in association with Visa and MasterCard that lets you shop online securely with your existing NABIL Bank debit, credit and pre-paid card which may be used only on merchant websites that subscribe to services of "Verified By Visatm" (VbV) and MasterCard® SecureCodetm. 3D Secure Service provides you with a ONE TIME PASSWORD (OTP) to protect your online transactions just like you use your PIN at the ATM.
```

**https://www.nabilbank.com/service/nabil-visa--domestic-prepaid-card**  
*Nabil Visa - Domestic Prepaid Card* · `service-nabil-visa-domestic-prepaid-card#0`

```
Nabil Visa - Domestic Prepaid Card
With NabilSmart Visa domestic, carry your cash digitally while you are on trips for business or leisure.

Enjoy the comfort of hassle-free withdrawal of your cash or make purchases easily with the widest Visa Network.

Key Features
Instant
(over the counter) Issuance of card.

Secure Chip card
with Primary method of PIN verification for ATM & POS.

Easy and convenient
financial transaction and withdrawal with Wide VISA Network
Wide acceptance
within Nepal, India and Bhutan
Enhanced Security
while shopping online with an on the go e-secure Digital security system.

Easy Tap & Pay
contactless technology that doesn’t require PIN verification for the transaction **
Real-Time
Card Deactivation/Activation & transaction history through Nabil SmartBank.
```

</details>

---

## 21. `q20` — process

**Question:** can i clear the loan before time

**Answer:**

> No, you cannot clear the loan before the maturity date for Nabil FoneLoan, as prepayment is not allowed for this product. However, for an education loan to Australia or New Zealand destinations, you can prepay the outstanding amount within one year after the loan has been active for at least one year, except in cases of visa rejection. [source: https://www.nabilbank.com/product/education-loan]

| | |
|---|---|
| **Grade** | partial |
| **Reason** | The FoneLoan early-repayment restriction is supported by a retrieved but uncited FAQ passage; the cited education-loan passage does not support the answer to this question. |

<details><summary><b>Cited pages (1)</b> — check every fact against these</summary>

**https://www.nabilbank.com/product/education-loan**  
*Education Loan in Nepal – Student Loan for Study Costs* · `product-education-loan#4`

```
and New Zealand destinations, property having 4 feet access can be considered if the property is located in Kathmandu/Lalitpur Metropolitan city.

- In the case of an Education loan for Australia and New Zealand destinations, the customer can prepay the outstanding amount within one year time but the loan should be active for at least 1 year as such file closure and property release before one year is not allowed except visa rejection case.

Prepayment change will not be applicable in case of visa rejection.

Fees & Charges
```

</details>

<details><summary>Other passages retrieved, not cited (4)</summary>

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

---

## 22. `q43` — features

**Question:** how fast do i get cash against gold

**Answer:**

> You can receive funds within 1 hour of loan approval with the Nabil Instant Gold Loan. [https://www.nabilbank.com/product/nabil-instant-gold-loan]

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The answer’s statement that funds are disbursed within one hour of loan approval matches the cited gold-loan information. |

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
- Invoice mandatorily required in case of loan amount of more than Rs.

1 million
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

**https://www.nabilbank.com/nabilbank/products/individual-loans**  
*Individual Loans* · `nabilbank-products-individual-loans#3`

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

</details>

---

## 23. `q11` — documents

**Question:** what do i need to bring for a gen n acount

**Answer:**

> To open a Nabil Gen-N account, you need to bring the following documents:
> - Application form
> - PP size Photograph
> - Citizenship/Passport
> - Location Map
> - Signature Specimen [https://www.nabilbank.com/faqs]

| | |
|---|---|
| **Grade** | correct |
| **Reason** | All five documents listed for opening a Gen-N account are supported by the cited requirements. |

<details><summary><b>Cited pages (3)</b> — check every fact against these</summary>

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

**https://www.nabilbank.com/faqs**  
*FAQ: Deposits* · `faqs#6bebf79c-2283-4141-bd8b-b52d26733fcc`

```
Q: Who can open Nabil Gen-N Account?
A: Any Nepalese citizen 18 years and above can open an account under this scheme.
```

</details>

<details><summary>Other passages retrieved, not cited (2)</summary>

**https://www.nabilbank.com/product/nabil-gen-n-account**  
*Nabil Gen-N Savings Account* · `product-nabil-gen-n-account#0`

```
Nabil Gen-N Account
Nabil Gen-N is a digital savings deposit scheme designed for today’s generation.

This account is a perfect reflection of the New Generation's lifestyle who value the ease of banking and the speed of transactions to a greater extent.
```

**https://www.nabilbank.com/product/nabil-gen-n-account**  
*Nabil Gen-N Savings Account* · `product-nabil-gen-n-account#2`

```
(within Nepal) - Free Nabil e-secure (e-commerce) re-registration - Nabil Education Loan: Preferential Rate - DMAT: Free for first year - MeroShare:

Free for first year * No subscription fee for year 1, from next year onwards, cardholder has to spend minimum of NPR 100,000 (including purchases and e-commerce) to apply for waiver.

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

---

## 24. `q22` — features

**Question:** whats the point of foneloan if i already carry a credit card

**Answer:**

> Nabil FoneLoan offers a few key differences compared to a traditional credit card:
>
> - It is a virtual credit card service, meaning you don't receive a physical card.
> - You don't need to visit the bank or submit a salary certificate to apply.
> - It allows for instant loan disbursement through the Nabil SmartBank mobile app.
> - It doesn't allow multiple loans simultaneously, even if the total amount is within your credit limit; each loan needs to be settled before applying for another one.
>
> These features make Nabil FoneLoan more convenient and flexible for certain needs, especially for small, short-term loans. [https://www.nabilbank.com/faqs] [https://www.nabilbank.com/service/nabil-foneloan]

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The cited FAQ supports the key differences, including the virtual-card format and the requirement to settle one FoneLoan before applying for another. |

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

## 25. `q38` — fees

**Question:** what rate do savings accounts pay right now

**Answer:**

> Nabil Bank's savings accounts currently pay the following interest rates:
>
> - Nabil General Savings: 2.75%
> - Nabil Premium Payroll Savings: 2.77%
> - Nabil Bachat Yojana: 3.15%
> - Nabil Lok Bachat Khata: 3.01%
> - Nabil Nari Bachat: 3.01%
>
> These rates are as of the information provided in the passages. [source: https://www.nabilbank.com/nabilbank/products/individual-deposits]

| | |
|---|---|
| **Grade** | correct |
| **Reason** | The listed savings rates are supported by the cited interest-rate and deposit-product pages. |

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

**https://www.nabilbank.com/nabilbank/products/individual-deposits**  
*Individual Deposits* · `nabilbank-products-individual-deposits#8`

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

**https://www.nabilbank.com/nabilbank/products/individual-deposits**  
*Individual Deposits* · `nabilbank-products-individual-deposits#0`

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
NABIL NRN Savings account has been developed to facilitate the NRN toiling in the foreign land.

With this, NRN'S can now directly deposit their valuable earning to their own saving/Fixed Deposit account.

The main objective of this account is to bestow the NRN with the best return in their home nation.

- Interest Rate
- Minimum Deposit: USD 1000 or equivalent (except for interest credit account of TD or account opened only for the purpose of making payment via banking channels)
Features
- Minimum Deposit: USD 1,000 or equivalent for Fixed Deposit
- Currency: USD, AUD, GBP
- Higher Interest Rate with secured investment avenues.

- Free nBank Web (Internet Banking)
- No conversion charges of FCY deposit into NPR deposit .
```

</details>

---
