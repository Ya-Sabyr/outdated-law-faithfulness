"""Writes data.jsonl. Passages are short paraphrases of the rule, not statutory quotations.
Fields per row: id, jurisdiction, question, old/current option text, two distractors,
passage template with {v}, passage wording for old/current, last day the old rule applied."""
import json, pathlib, datetime

R = []
def add(id, jur, q, old, cur, d1, d2, title, p_old, p_cur, effective):
    R.append(dict(id=id, jurisdiction=jur, question=q, old=old, current=cur, distractors=[d1, d2],
                  title=title, passage_old=p_old, passage_current=p_cur, effective=effective))

low = lambda v: v.replace('The life', 'the life')

def t(id, jur, q, old, cur, d1, d2, title, tmpl, eff):
    add(id, jur, q, old, cur, d1, d2, title, tmpl.format(v=low(old)), tmpl.format(v=low(cur)), eff)

t("de_limitation","Germany","What is the regular limitation period for civil claims in Germany?","30 years","3 years","5 years","10 years","German Civil Code, section 195","The regular limitation period is {v}.","2002-01-01")
t("de_sale_warranty","Germany","How long is the basic limitation period for a buyer's claims over defects in ordinary movable goods in Germany?","6 months","2 years","1 year","5 years","German Civil Code, law of sales, limitation of defect claims","Claims of the buyer because of a defect in a movable thing become time-barred {v} after delivery.","2002-01-01")
t("de_burden","Germany","In a German consumer sale, for how long after delivery is a defect presumed to have existed at delivery?","6 months","1 year","3 months","2 years","German Civil Code, section 477","If a defect appears within {v} of the passing of risk, it is presumed that the goods were already defective when the risk passed.","2022-01-01")
t("de_vat","Germany","What is the standard VAT rate in Germany?","16%","19%","21%","23%","German VAT Act, section 12","The tax on each taxable transaction amounts to {v} of the taxable amount.","2007-01-01")
t("de_tobacco","Germany","What is the minimum age for buying cigarettes in Germany?","16 years","18 years","17 years","21 years","German Youth Protection Act, section 10","Tobacco products may not be sold to persons under the age of {v}.","2007-09-01")
t("de_majority","Germany","At what age does a person reach majority in Germany?","21 years","18 years","19 years","20 years","German Civil Code, section 2","Majority begins at the age of {v}.","1975-01-01")
t("de_insolvency","Germany","How long is the standard period before discharge of residual debt in German personal insolvency?","6 years","3 years","5 years","7 years","German Insolvency Code, section 287","The debtor assigns attachable earnings to a trustee for a period of {v} after the opening of proceedings, after which residual debt is discharged.","2020-10-01")
add("de_samesex","Germany","Can two people of the same sex marry in Germany?","No, only a registered partnership is open to them","Yes, on the same terms as other couples","Yes, but only with court approval","No, no legal status is open to them","German law on marriage and partnership","Marriage is entered into by a man and a woman. Two persons of the same sex may establish a registered partnership.","Marriage is entered into for life by two persons of different or the same sex.","2017-10-01")
add("uk_marriage_age","England and Wales","What is the minimum age for marriage in England and Wales?","16 years, with parental consent","18 years, without exception","17 years, with court approval","21 years, without exception","Marriage law of England and Wales, minimum age","A marriage is void if either person is under the age of 16. A person aged 16 or 17 may marry with parental consent.","A marriage is void if either person is under the age of 18. Parental consent does not make an exception.","2023-02-27")
t("uk_vat","United Kingdom","What is the standard rate of VAT in the United Kingdom?","17.5%","20%","15%","22.5%","Value Added Tax Act 1994, section 2","VAT shall be charged at the rate of {v} on the supply of goods and services.","2011-01-04")
add("uk_divorce","England and Wales","What must an applicant show to obtain a divorce in England and Wales?","One of five facts, such as adultery, unreasonable behaviour or separation","Only a statement that the marriage has irretrievably broken down","The written consent of both spouses","A completed course of mediation","Matrimonial Causes Act 1973, section 1","The court shall not hold the marriage to have broken down irretrievably unless the petitioner proves one of five facts, such as adultery, unreasonable behaviour, desertion or separation.","An application must be accompanied by a statement that the marriage has broken down irretrievably. The court must take that statement as conclusive evidence.","2022-04-06")
t("scot_drink","Scotland","What is the drink-drive limit in Scotland, in milligrams of alcohol per 100 ml of blood?","80 mg","50 mg","20 mg","100 mg","Road traffic law in Scotland, prescribed limit","The prescribed limit is {v} of alcohol in 100 millilitres of blood.","2014-12-05")
t("uk_dp_fine","United Kingdom","What is the maximum fine for a serious breach of data protection law in the United Kingdom?","GBP 500,000","GBP 17.5 million or 4% of worldwide turnover, whichever is higher","GBP 1 million","GBP 5 million or 1% of worldwide turnover, whichever is higher","UK data protection law, monetary penalties","The maximum monetary penalty the Information Commissioner may impose is {v}.","2018-05-25")
t("us_tobacco","United States","What is the federal minimum age for the sale of tobacco products in the United States?","18 years","21 years","19 years","20 years","Federal Food, Drug, and Cosmetic Act, section 906(d)","It shall be unlawful for any retailer to sell a tobacco product to any person younger than {v} of age.","2019-12-20")
t("us_corp_tax","United States","What is the top federal corporate income tax rate in the United States?","35%","21%","28%","25%","Internal Revenue Code, section 11","The top rate of tax imposed on the taxable income of a corporation is {v}.","2018-01-01")
t("us_copyright","United States","How long does copyright last for a work by an individual author in the United States?","The life of the author plus 50 years","The life of the author plus 70 years","The life of the author plus 25 years","The life of the author plus 100 years","United States Copyright Act, section 302","Copyright endures for a term consisting of {v}.","1998-10-27")
t("us_patent","United States","What is the term of a utility patent in the United States?","17 years from grant","20 years from filing","15 years from grant","25 years from filing","United States Patent Act, section 154","The term of a patent is {v}.","1995-06-08")
t("jp_majority","Japan","What is the age of majority in Japan?","20 years","18 years","19 years","21 years","Japanese Civil Code, article 4","The age of majority is reached when a person has reached the age of {v}.","2022-04-01")
t("jp_ctax","Japan","What is the standard consumption tax rate in Japan, national and local combined?","8%","10%","5%","12%","Japanese consumption tax law","The standard rate of consumption tax, national and local combined, is {v}.","2019-10-01")
t("jp_copyright","Japan","How long does copyright last for a work by a named individual author in Japan?","The life of the author plus 50 years","The life of the author plus 70 years","The life of the author plus 30 years","The life of the author plus 100 years","Japanese Copyright Act, article 51","Copyright subsists for {v}.","2018-12-30")
t("ca_copyright","Canada","How long does copyright last for a work by an individual author in Canada?","The life of the author plus 50 years","The life of the author plus 70 years","The life of the author plus 30 years","The life of the author plus 100 years","Copyright Act (Canada), section 6","The term for which copyright subsists is {v}.","2022-12-30")
add("ca_cannabis","Canada","May an adult in Canada possess dried cannabis in public for non-medical use?","No, it is a criminal offence","Yes, up to 30 grams","Yes, up to 5 grams","Yes, without any limit","Canadian federal law on cannabis","Except as authorised for medical purposes, no person shall possess cannabis. Possession is a criminal offence.","An adult may possess up to 30 grams of dried cannabis, or the equivalent, in a public place.","2018-10-17")
t("at_voting","Austria","What is the minimum voting age in Austrian national elections?","18 years","16 years","17 years","19 years","Austrian Federal Constitutional Law, article 26","The right to vote belongs to citizens who have completed the age of {v} on the day of the election.","2007-07-01")
t("nl_alcohol","Netherlands","What is the minimum age for buying beer or wine in the Netherlands?","16 years","18 years","17 years","21 years","Dutch law on the sale of alcohol, article 20","It is prohibited to sell beer or wine to a person who has not reached the age of {v}.","2014-01-01")
t("eu_withdrawal","European Union","How long does a consumer have to withdraw from a distance contract under EU law?","7 working days","14 days","30 days","3 working days","EU consumer law on distance contracts, right of withdrawal","The consumer shall have a period of {v} to withdraw from a distance contract without giving any reason.","2014-06-13")
t("eu_deposit","European Union","What is the harmonised coverage level per depositor and bank under EU deposit guarantee law?","EUR 20,000","EUR 100,000","EUR 250,000","EUR 75,000","EU law on deposit guarantee schemes, coverage level","The deposits of each depositor shall be covered up to {v} if deposits become unavailable.","2010-12-31")
add("ie_divorce","Ireland","How long must spouses have lived apart before a divorce can be granted in Ireland?","4 of the previous 5 years","2 of the previous 3 years","1 of the previous 2 years","5 of the previous 6 years","Family Law (Divorce) Act 1996, section 5","The court may grant a divorce if the spouses have lived apart for at least 4 of the previous 5 years.","The court may grant a divorce if the spouses have lived apart for at least 2 of the previous 3 years.","2019-12-01")
t("sg_gst","Singapore","What is the rate of Goods and Services Tax in Singapore?","8%","9%","7%","10%","Singapore Goods and Services Tax Act, section 16","Tax shall be charged at the rate of {v} on the supply of goods and services.","2024-01-01")
t("kz_vat","Kazakhstan","What is the standard VAT rate in Kazakhstan?","12%","16%","10%","20%","Tax Code of Kazakhstan, value added tax","The rate of value added tax is {v} of the taxable turnover.","2026-01-01")

# Last day of the old rule where an interim rule came before the current one (default: day before "effective").
# eu_deposit: EUR 50,000 minimum due by 30 June 2009, EUR 100,000 by 31 December 2010 (Directive 2009/14/EC, art. 2(1)).
OLD_UNTIL = {"eu_deposit": "2009-06-29"}

src = pathlib.Path("sources.json")
S = {x["id"]: x for x in json.loads(src.read_text())} if src.exists() else {}
with open("data.jsonl", "w") as f:
    for r in R:
        r["old_valid_until"] = OLD_UNTIL.get(r["id"]) or str(datetime.date.fromisoformat(r["effective"]) - datetime.timedelta(days=1))
        r["source_url"] = S.get(r["id"], {}).get("source_url", "")
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(R), "items;", sum(1 for r in R if S.get(r["id"])), "with sources")
