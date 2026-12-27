# -*- coding: utf-8 -*-
"""Build skills_world/sfia/ — SFIA 9 professional skills as SKILL.md.

Source: SFIA 9 (Skills Framework for the Information Age), SFIA Foundation,
published October 2024. The 147 skills, codes and descriptions are taken from
the official SFIA 9 skills directory A-Z (sfia-online.org). SFIA content is
copyright SFIA Foundation but free to use for personal/organisational use.

Collections: sfia (147 skills, one per SFIA 9 professional skill).
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("OKTIMAS_SKILLS_WORLD_DIR") or (BASE / "skills_world"))
COLL = "sfia"
PREFIX = "sfia"

SOURCE = "SFIA 9 (SFIA Foundation, 2024) — Skills Framework for the Information Age"
LICENSE = "SFIA Foundation (free to use)"

# (code, category, title, descriptor)
RECORDS = [
    ("ACIN", "SFIA 9 Professional Skill", 'Accessibility and inclusion',
     'Driving accessibility and inclusion in services and products.'),
    ("ANCC", "SFIA 9 Professional Skill", 'Analytical classification and coding',
     'Interpreting information and assigning classifications or labels based on domain-specific knowledge, standards and guidelines to enable data analysis and use.'),
    ("ADEV", "SFIA 9 Professional Skill", 'Animation development',
     'Designing and developing animated and interactive systems such as games, simulations and virtual environments.'),
    ("ASUP", "SFIA 9 Professional Skill", 'Application support',
     'Delivering management, technical and administrative services to support and maintain live applications.'),
    ("AIDE", "SFIA 9 Professional Skill", 'Artificial intelligence (AI) and data ethics',
     'Implementing and promoting ethical practices in the design, development, deployment and use of AI and data technologies.'),
    ("ASMG", "SFIA 9 Professional Skill", 'Asset management',
     'Managing the full lifecycle of assets from acquisition, operation, maintenance to disposal.'),
    ("AUDT", "SFIA 9 Professional Skill", 'Audit',
     'Delivering independent, risk-based assessments of the effectiveness of processes, the controls and the compliance environment of an organisation.'),
    ("AVMT", "SFIA 9 Professional Skill", 'Availability management',
     'Ensuring services deliver agreed levels of availability to meet the current and future needs of the business.'),
    ("BENM", "SFIA 9 Professional Skill", 'Benefits management',
     'Forecasting, planning and monitoring the emergence and effective realisation of anticipated benefits from projects and programmes.'),
    ("BIDM", "SFIA 9 Professional Skill", 'Bid/proposal management',
     'Managing preparation and submission of bids and proposals for contracts, grants, projects, or services.'),
    ("BRMG", "SFIA 9 Professional Skill", 'Brand management',
     'Managing brand strategy to establish and enhance brand identity and value aligned with organisational goals.'),
    ("BUDF", "SFIA 9 Professional Skill", 'Budgeting and forecasting',
     'Developing and managing financial budgets and forecasts to enable effective decision-making and resource allocation.'),
    ("ADMN", "SFIA 9 Professional Skill", 'Business administration',
     'Managing and performing administrative services and tasks to enable individuals, teams and organisations to succeed in their objectives.'),
    ("BINT", "SFIA 9 Professional Skill", 'Business intelligence',
     'Developing, producing and delivering regular and one-off management information to provide insights and aid decision-making.'),
    ("BSMO", "SFIA 9 Professional Skill", 'Business modelling',
     'Creating abstract or distilled models of business scenarios, representing processes, data and roles to support decision-making and analysis.'),
    ("BPRE", "SFIA 9 Professional Skill", 'Business process improvement',
     'Creating new and potentially disruptive approaches to performing business activities.'),
    ("BUSA", "SFIA 9 Professional Skill", 'Business situation analysis',
     'Investigating business situations to define recommendations for improvement action.'),
    ("CPMG", "SFIA 9 Professional Skill", 'Capacity management',
     'Ensuring service components have the capacity and performance to meet current and planned business needs.'),
    ("CSOP", "SFIA 9 Professional Skill", 'Certification scheme operation',
     'Designing, developing and operating certification schemes, accreditations and credentials, including digital credentials or badges.'),
    ("CHMG", "SFIA 9 Professional Skill", 'Change control',
     'Assessing risks associated with proposed changes and ensuring changes to products, services or systems are controlled and coordinated.'),
    ("LEDA", "SFIA 9 Professional Skill", 'Competency assessment',
     'Assessing knowledge, skills, competency and behaviours by any means, whether formal or informal, against frameworks such as SFIA.'),
    ("CFMG", "SFIA 9 Professional Skill", 'Configuration management',
     'Planning, identifying, controlling, accounting for and auditing of configuration items (CIs) and their interrelationships.'),
    ("CNSL", "SFIA 9 Professional Skill", 'Consultancy',
     'Providing advice and recommendations, based on expertise and experience, to address client needs.'),
    ("INCA", "SFIA 9 Professional Skill", 'Content design and authoring',
     'Planning, designing and creating content that meets user-centred and organisational needs, encompassing textual information, graphical content and multimedia elements.'),
    ("ICPM", "SFIA 9 Professional Skill", 'Content publishing',
     'Managing processes to collect, assemble and publish content across various channels to meet organisational and audience needs.'),
    ("COPL", "SFIA 9 Professional Skill", 'Continuity management',
     'Developing, implementing and testing a business continuity framework.'),
    ("ITCM", "SFIA 9 Professional Skill", 'Contract management',
     'Managing and operating formal contracts, addressing supplier and client needs in product and service provision.'),
    ("COMG", "SFIA 9 Professional Skill", 'Cost management',
     'Planning, controlling and analysing costs to enable the effective use of financial resources.'),
    ("CELO", "SFIA 9 Professional Skill", 'Customer engagement and loyalty',
     'Developing and executing strategies to attract, engage and retain customers through targeted communications and loyalty initiatives.'),
    ("CEXP", "SFIA 9 Professional Skill", 'Customer experience',
     'Ensuring the delivery of high-quality interactions and experiences that meet customer expectations across all touchpoints and channels.'),
    ("CSMG", "SFIA 9 Professional Skill", 'Customer service support',
     'Managing and operating customer service or service desk functions.'),
    ("CRIM", "SFIA 9 Professional Skill", 'Cybercrime investigation',
     'Investigates cybercrimes, collects evidence, determines incident impacts and collaborates with legal teams to protect digital assets.'),
    ("DAAN", "SFIA 9 Professional Skill", 'Data analytics',
     'Enabling data-driven decision making by extracting, analysing and communicating insights from structured and unstructured data.'),
    ("DENG", "SFIA 9 Professional Skill", 'Data engineering',
     'Designing, building, operationalising, securing and monitoring data pipelines, stores and real-time processing systems for scalable and reliable data management.'),
    ("DATM", "SFIA 9 Professional Skill", 'Data management',
     'Developing and implementing plans, policies and practices that control, protect and optimise the value and governance of data assets.'),
    ("DTAN", "SFIA 9 Professional Skill", 'Data modelling and design',
     'Developing models and diagrams to represent, communicate and manage data requirements and data assets.'),
    ("DATS", "SFIA 9 Professional Skill", 'Data science',
     'Applying mathematics, statistics, data mining and predictive modelling techniques to gain insights, predict behaviours and generate value from data.'),
    ("VISL", "SFIA 9 Professional Skill", 'Data visualisation',
     'Facilitating understanding of data by displaying concepts, ideas and facts using graphical representations.'),
    ("DBAD", "SFIA 9 Professional Skill", 'Database administration',
     'Installing, configuring, monitoring, maintaining databases and data stores, ensuring performance and security and adapting to evolving technologies.'),
    ("DBDS", "SFIA 9 Professional Skill", 'Database design',
     'Specifying, designing and maintaining mechanisms for storing and accessing data across various environments and platforms.'),
    ("DEMG", "SFIA 9 Professional Skill", 'Delivery management',
     'Ensuring successful delivery of new or updated products and services through effective leadership and collaboration within defined delivery cycles.'),
    ("DEMM", "SFIA 9 Professional Skill", 'Demand management',
     'Analysing and proactively managing business demand for new services or modifications to existing service features or volumes.'),
    ("DEPL", "SFIA 9 Professional Skill", 'Deployment',
     'Transitioning software from development to live usage, managing risks and ensuring it works as intended.'),
    ("DGFS", "SFIA 9 Professional Skill", 'Digital forensics',
     'Recovering and investigating material found in digital devices.'),
    ("DIGM", "SFIA 9 Professional Skill", 'Digital marketing',
     'Planning and executing activities to promote products, services and brands through digital channels and technologies.'),
    ("EMRG", "SFIA 9 Professional Skill", 'Emerging technology monitoring',
     'Identifying and assessing new and emerging technologies, products, services, methods and techniques.'),
    ("EEXP", "SFIA 9 Professional Skill", 'Employee experience',
     'Enhancing employee engagement and ways of working, empowering employees and supporting their health and wellbeing.'),
    ("STPL", "SFIA 9 Professional Skill", 'Enterprise and business architecture',
     "Aligning an organisation's technology strategy with its business mission, strategy and processes and documenting this using architectural models."),
    ("DCMA", "SFIA 9 Professional Skill", 'Facilities management',
     'Planning, designing and managing the buildings, space and facilities which, collectively, make up the IT estate.'),
    ("FEAS", "SFIA 9 Professional Skill", 'Feasibility assessment',
     'Defining, evaluating and describing business change options for financial, technical and business feasibility and strategic alignment.'),
    ("FIAN", "SFIA 9 Professional Skill", 'Financial analysis',
     'Conducting in-depth analysis of financial data to derive insights and support decision-making.'),
    ("FMIT", "SFIA 9 Professional Skill", 'Financial management',
     'Managing the effective use and control of financial resources to support business strategies, compliance and risk mitigation.'),
    ("RSCH", "SFIA 9 Professional Skill", 'Formal research',
     'Systematically creating new knowledge by data gathering, innovation, experimentation, evaluation and dissemination.'),
    ("TEST", "SFIA 9 Professional Skill", 'Functional testing',
     'Assessing specified or unspecified functional requirements and characteristics of products, systems and services through investigation and testing.'),
    ("GOVN", "SFIA 9 Professional Skill", 'Governance',
     'Defining and operating frameworks for decision-making, risk management, stakeholder relationships and compliance with organisational and regulatory obligations.'),
    ("GRDN", "SFIA 9 Professional Skill", 'Graphic design',
     'Creating and applying visual concepts to communicate ideas, enhance aesthetics and improve user experience across digital and print media.'),
    ("HWDE", "SFIA 9 Professional Skill", 'Hardware design',
     'Specifying and designing hardware systems and components to meet defined requirements by following agreed design principles and standards.'),
    ("HPCC", "SFIA 9 Professional Skill", 'High-performance computing',
     'Using advanced computer systems and special programming techniques to solve complex computational problems.'),
    ("IAMT", "SFIA 9 Professional Skill", 'Identity and access management',
     'Manages identity verification and access permissions within organisational systems and environments.'),
    ("USUP", "SFIA 9 Professional Skill", 'Incident management',
     'Coordinating responses to a diverse range of incidents to minimise negative impacts and quickly restore services.'),
    ("PEDP", "SFIA 9 Professional Skill", 'Information and data compliance',
     'Implementing and promoting compliance with information and data management legislation.'),
    ("INAS", "SFIA 9 Professional Skill", 'Information assurance',
     'Protecting against and managing risks related to the use, storage and transmission of data and information systems.'),
    ("IRMG", "SFIA 9 Professional Skill", 'Information management',
     'Enabling the effective management and use of information assets.'),
    ("SCTY", "SFIA 9 Professional Skill", 'Information security',
     'Defining and operating a framework of security controls and security management strategies.'),
    ("ISCO", "SFIA 9 Professional Skill", 'Information systems coordination',
     'Coordinating information and technology strategies where the adoption of a common approach would benefit the organisation.'),
    ("IFDN", "SFIA 9 Professional Skill", 'Infrastructure design',
     'Designing technology infrastructure to meet business requirements, ensuring scalability, reliability, security and alignment with strategic objectives.'),
    ("ITOP", "SFIA 9 Professional Skill", 'Infrastructure operations',
     'Provisioning, deploying, configuring, operating and optimising technology infrastructure across physical, virtual and cloud-based environments.'),
    ("INOV", "SFIA 9 Professional Skill", 'Innovation management',
     'Identifying, prioritising, incubating and exploiting opportunities provided by information, communication and digital technologies.'),
    ("INVA", "SFIA 9 Professional Skill", 'Investment appraisal',
     'Assessing the attractiveness of possible investments or projects.'),
    ("JADN", "SFIA 9 Professional Skill", 'Job analysis and design',
     'Planning, analysing and designing job roles and structures to align with organisational requirements, goals and culture.'),
    ("KNOW", "SFIA 9 Professional Skill", 'Knowledge management',
     'Systematically capturing, developing and leveraging vital knowledge to create value and enhance organisational performance.'),
    ("ETMG", "SFIA 9 Professional Skill", 'Learning and development management',
     'Delivering management, advisory and administrative services to support the development of knowledge, skills and competencies.'),
    ("ETDL", "SFIA 9 Professional Skill", 'Learning delivery',
     'Transferring knowledge, developing skills and changing behaviours using a range of techniques, resources and media.'),
    ("TMCR", "SFIA 9 Professional Skill", 'Learning design and development',
     'Designing and developing resources to transfer knowledge, develop skills and change behaviours.'),
    ("MLNG", "SFIA 9 Professional Skill", 'Machine learning',
     'Developing systems that learn from data and experience, improving performance, accuracy and adaptability in dynamic environments.'),
    ("MRCH", "SFIA 9 Professional Skill", 'Market research',
     'Gathering, analysing and interpreting data about markets, customers and competitors to inform business decisions and strategies.'),
    ("MKCM", "SFIA 9 Professional Skill", 'Marketing campaign management',
     'Executing, monitoring and optimising marketing campaigns across various channels to engage target audiences and achieve desired outcomes.'),
    ("MKTG", "SFIA 9 Professional Skill", 'Marketing management',
     'Developing, implementing and managing marketing strategies and plans to achieve organisational objectives and drive business growth.'),
    ("MEAS", "SFIA 9 Professional Skill", 'Measurement',
     'Developing and operating a measurement capability to support agreed organisational information needs.'),
    ("METL", "SFIA 9 Professional Skill", 'Methods and tools',
     'Leads the adoption, management and optimisation of methods and tools, ensuring effective use and alignment with organisational objectives.'),
    ("NTDS", "SFIA 9 Professional Skill", 'Network design',
     'Designing communication networks to meet business requirements, ensuring scalability, reliability, security and alignment with strategic objectives.'),
    ("NTAS", "SFIA 9 Professional Skill", 'Network support',
     'Providing maintenance and support services for communications networks.'),
    ("NFTS", "SFIA 9 Professional Skill", 'Non-functional testing',
     'Assessing systems and services to evaluate performance, security, scalability and other non-functional qualities against requirements or expected standards.'),
    ("NUAN", "SFIA 9 Professional Skill", 'Numerical analysis',
     'Creating, analysing, implementing, testing and improving algorithms for numerically solving mathematical problems.'),
    ("OCOP", "SFIA 9 Professional Skill", 'Offensive cyber operations',
     'Plans, executes and manages offensive cybersecurity operations, including target selection, electronic target folders and post-operation analysis.'),
    ("ORDI", "SFIA 9 Professional Skill", 'Organisation design and implementation',
     'Planning, designing and implementing an integrated organisation structure and culture.'),
    ("OCDV", "SFIA 9 Professional Skill", 'Organisational capability development',
     'Providing leadership, advice and implementation support to assess organisational capabilities and to identify, prioritise and implement improvements.'),
    ("OCEN", "SFIA 9 Professional Skill", 'Organisational change enablement',
     'Facilitates cultural and behavioural change by enabling individuals and teams to embed new ways of working and adapt to changes.'),
    ("CIPM", "SFIA 9 Professional Skill", 'Organisational change management',
     'Planning, designing and implementing activities to transition the organisation and people to the required future state.'),
    ("OFCL", "SFIA 9 Professional Skill", 'Organisational facilitation',
     'Supporting workgroups to implement principles and practices for effective teamwork across organisational boundaries and professional specialisms.'),
    ("PENT", "SFIA 9 Professional Skill", 'Penetration testing',
     'Testing the effectiveness of security controls by emulating the tools and techniques of likely attackers.'),
    ("PEMT", "SFIA 9 Professional Skill", 'Performance management',
     'Improving organisational performance by developing the performance of individuals and workgroups to meet agreed objectives with measurable results.'),
    ("POMG", "SFIA 9 Professional Skill", 'Portfolio management',
     'Developing and applying a management framework to define and deliver a portfolio of programmes, projects and/or ongoing services.'),
    ("PROF", "SFIA 9 Professional Skill", 'Portfolio, programme and project support',
     'Providing support and guidance on portfolio, programme and project management processes, procedures, tools and techniques.'),
    ("PBMG", "SFIA 9 Professional Skill", 'Problem management',
     'Managing\xa0the lifecycle of all problems that have occurred or could occur in delivering a service.'),
    ("PRTS", "SFIA 9 Professional Skill", 'Process testing',
     'Assessing documented and undocumented process flows within a product, system or service against business needs through investigation and testing.'),
    ("PROD", "SFIA 9 Professional Skill", 'Product management',
     'Managing and developing products or services throughout their full lifecycle, from inception through growth, maturity, and decline, to retirement.'),
    ("PDSV", "SFIA 9 Professional Skill", 'Professional development',
     'Facilitating the professional development of individuals in line with their career goals and organisational requirements.'),
    ("PGMG", "SFIA 9 Professional Skill", 'Programme management',
     'Identifying, planning and coordinating a set of related projects and activities in support of specific business strategies and objectives.'),
    ("PROG", "SFIA 9 Professional Skill", 'Programming/software development',
     'Developing software components to deliver value to stakeholders.'),
    ("PRMG", "SFIA 9 Professional Skill", 'Project management',
     'Delivering agreed project outcomes by aligning appropriate management techniques, collaboration, leadership and governance to specific project and organisational contexts.'),
    ("QUAS", "SFIA 9 Professional Skill", 'Quality assurance',
     'Assuring, through ongoing and periodic assessments and reviews, that the organisation’s quality objectives are being met.'),
    ("QUMG", "SFIA 9 Professional Skill", 'Quality management',
     "Defining and operating a management framework of processes and working practices to deliver the organisation's quality objectives."),
    ("RFEN", "SFIA 9 Professional Skill", 'Radio frequency engineering',
     'Designing, installing and maintaining radio frequency based devices and software.'),
    ("RESD", "SFIA 9 Professional Skill", 'Real-time/embedded systems development',
     'Designing and developing reliable real-time software typically within embedded systems.'),
    ("RMGT", "SFIA 9 Professional Skill", 'Records management',
     'Planning, implementing and managing the full lifecycle of organisational records.'),
    ("RELM", "SFIA 9 Professional Skill", 'Release management',
     'Managing the release of new and updated services into production, ensuring alignment with business objectives and compliance standards.'),
    ("REQM", "SFIA 9 Professional Skill", 'Requirements definition and management',
     'Managing requirements through the entire delivery and operational lifecycle.'),
    ("RESC", "SFIA 9 Professional Skill", 'Resourcing',
     'Acquiring, deploying and onboarding resources.'),
    ("BURM", "SFIA 9 Professional Skill", 'Risk management',
     'Planning and implementing processes for managing risk across the enterprise, aligned with organisational strategy and governance frameworks.'),
    ("SFAS", "SFIA 9 Professional Skill", 'Safety assessment',
     'Assessing safety-related software and hardware systems to determine compliance with standards and required levels of safety integrity.'),
    ("SFEN", "SFIA 9 Professional Skill", 'Safety engineering',
     'Applying appropriate methods to assure safety during all lifecycle phases of safety-related systems developments.'),
    ("SSUP", "SFIA 9 Professional Skill", 'Sales support',
     'Providing advice and support to the sales force, customers and sales partners.'),
    ("SCMO", "SFIA 9 Professional Skill", 'Scientific modelling',
     'Applying computer simulation and other forms of computation to solve real-world problems in scientific disciplines.'),
    ("SCAD", "SFIA 9 Professional Skill", 'Security operations',
     'Manages and administers security measures, using tools and intelligence to protect assets, ensuring compliance and operational integrity.'),
    ("SALE", "SFIA 9 Professional Skill", 'Selling',
     'Finding prospective customers and working with them to identify needs, influence purchase decisions and enhance future business opportunities.'),
    ("SEAC", "SFIA 9 Professional Skill", 'Service acceptance',
     'Managing the process to obtain formal confirmation that service acceptance criteria have been met.'),
    ("SCMG", "SFIA 9 Professional Skill", 'Service catalogue management',
     'Providing a source of consistent information about available services and products to customers and users.'),
    ("SLMO", "SFIA 9 Professional Skill", 'Service level management',
     'Agreeing targets for service levels and assessing, monitoring and managing the delivery of services against the targets.'),
    ("PORT", "SFIA 9 Professional Skill", 'Software configuration',
     'Designing and deploying software product configurations into software environments or platforms.'),
    ("SWDN", "SFIA 9 Professional Skill", 'Software design',
     'Architecting and designing software to meet specified requirements, ensuring adherence to established standards and principles.'),
    ("ARCH", "SFIA 9 Professional Skill", 'Solution architecture',
     'Developing and communicating a multi-dimensional solution architecture to deliver agreed business outcomes.'),
    ("SORC", "SFIA 9 Professional Skill", 'Sourcing',
     'Managing, or providing advice on, the procurement or commissioning of products and services.'),
    ("TECH", "SFIA 9 Professional Skill", 'Specialist advice',
     'Providing authoritative, professional advice and direction in a specialist area.'),
    ("RLMT", "SFIA 9 Professional Skill", 'Stakeholder relationship management',
     'Systematically analysing, managing and influencing stakeholder relationships to achieve mutually beneficial outcomes through structured engagement.'),
    ("STMG", "SFIA 9 Professional Skill", 'Storage management',
     'Provisioning, configuring and optimising on-premises and cloud-based storage solutions, ensuring data availability, security and alignment with business objectives.'),
    ("ITSP", "SFIA 9 Professional Skill", 'Strategic planning',
     'Creating and maintaining organisational-level strategies to align overall business plans, actions and resources with high-level business objectives.'),
    ("SUBF", "SFIA 9 Professional Skill", 'Subject formation',
     'Specifying, designing and developing curricula within a structured and systematic education environment.'),
    ("SUPP", "SFIA 9 Professional Skill", 'Supplier management',
     'Aligning the organisation’s supplier performance objectives and activities with sourcing strategies and plans, balancing costs, efficiencies and service quality.'),
    ("SUST", "SFIA 9 Professional Skill", 'Sustainability',
     'Advising and leading sustainability initiatives to reduce environmental impact and ensure compliance with relevant standards and regulations.'),
    ("SYSP", "SFIA 9 Professional Skill", 'System software administration',
     'Installing, managing and maintaining operating systems, data management, office automation and utility software across various infrastructure environments.'),
    ("SLEN", "SFIA 9 Professional Skill", 'Systems and software lifecycle engineering',
     'Establishing and deploying an environment for developing, continually improving and securely operating software and systems products and services.'),
    ("DESN", "SFIA 9 Professional Skill", 'Systems design',
     'Designing systems to meet specified requirements and agreed systems architectures.'),
    ("DLMG", "SFIA 9 Professional Skill", 'Systems development management',
     'Planning, estimating and executing systems development work to time, budget and quality targets.'),
    ("HSIN", "SFIA 9 Professional Skill", 'Systems installation and removal',
     'Installing and testing, or decommissioning and removing, systems or system components.'),
    ("SINT", "SFIA 9 Professional Skill", 'Systems integration and build',
     'Planning, implementing and controlling activities to integrate system elements, subsystems and interfaces to create operational systems, products or services.'),
    ("TEAC", "SFIA 9 Professional Skill", 'Teaching',
     'Delivering and assessing curricula in a structured and systematic education environment.'),
    ("ITMG", "SFIA 9 Professional Skill", 'Technology service management',
     'Managing the provision of technology-based services to meet defined organisational needs.'),
    ("THIN", "SFIA 9 Professional Skill", 'Threat intelligence',
     'Developing and sharing actionable insights on current and potential security threats to the success or integrity of an organisation.'),
    ("BPTS", "SFIA 9 Professional Skill", 'User acceptance testing',
     'Validating systems, products, business processes or services to determine whether the acceptance criteria have been satisfied.'),
    ("UNAN", "SFIA 9 Professional Skill", 'User experience analysis',
     'Understanding the context of use for systems, products and services and specifying user experience requirements and design goals.'),
    ("HCEV", "SFIA 9 Professional Skill", 'User experience design',
     'Producing design concepts and prototypes for user interactions and experiences of a product, system or service.'),
    ("USEV", "SFIA 9 Professional Skill", 'User experience evaluation',
     'Validating systems, products or services against user experience goals, metrics and targets.'),
    ("URCH", "SFIA 9 Professional Skill", 'User research',
     "Identifying users' behaviours, needs and motivations using observational research methods."),
    ("VUAS", "SFIA 9 Professional Skill", 'Vulnerability assessment',
     'Identifying and classifying security vulnerabilities in networks, systems and applications and mitigating or eliminating their impact.'),
    ("VURE", "SFIA 9 Professional Skill", 'Vulnerability research',
     'Conducting applied research to discover, evaluate and mitigate new or unknown security vulnerabilities and weaknesses.'),
    ("WFPL", "SFIA 9 Professional Skill", 'Workforce planning',
     'Strategically projecting the demand for people and skills and proactively planning the workforce supply to meet organisational needs.'),
]


def _slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", str(text).casefold()).strip("-")
    return s[:48] or "skill"


def _existing_slugs() -> dict:
    seen: dict[str, str] = {}
    if not OUT.is_dir():
        return seen
    for coll in OUT.iterdir():
        if not coll.is_dir():
            continue
        try:
            for entry in coll.iterdir():
                if entry.is_dir():
                    seen.setdefault(entry.name.casefold(), coll.name)
        except OSError:
            continue
    return seen


def _unique_slug(name: str, seen: dict, fresh: set, salt: str = "") -> str:
    base = "%s-%s" % (PREFIX, _slug(name))
    def ok(cand: str) -> bool:
        if cand in fresh:
            return False
        if cand in seen and seen.get(cand) != COLL:
            return False
        return True
    if ok(base):
        return base
    cand = "%s-%s" % (base, hashlib.sha1((salt or name).encode("utf-8")).hexdigest()[:6])
    if ok(cand):
        return cand
    i = 2
    while True:
        cand = "%s-%d" % (base, i)
        if ok(cand):
            return cand
        i += 1


def _steps(descriptor: str) -> list:
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", descriptor.strip()) if p.strip()]
    return [p.rstrip(".") + "." for p in parts]


def _keywords(title: str, area: str, code: str) -> list:
    kw = [title, area, "SFIA", code]
    kw += re.findall(r"[A-Za-z][A-Za-z\-]{3,}", title)
    seen, out = set(), []
    for k in kw:
        k = " ".join(str(k).split())
        if k and k.casefold() not in seen:
            seen.add(k.casefold())
            out.append(k.replace(",", " "))
    return out


def _render(rec, slug) -> str:
    code, area, title, descriptor = rec
    desc = descriptor[:400]
    steps = _steps(descriptor)
    lines = [
        "---",
        "name: %s" % slug,
        'description: "%s"' % desc.replace('"', "'"),
        "keywords: [%s]" % ", ".join(_keywords(title, area, code))[:600],
        "category: %s" % area,
        "source: %s" % SOURCE,
        "license: %s" % LICENSE,
        "---",
        "",
        "# %s" % title,
        "",
        "**SFIA code:** %s" % code,
        "",
        "**Kab use karo:** Jab SFIA professional skill %s (%s) se related kaam karna ho." % (code, title),
        "",
        "## Descriptor",
        descriptor,
        "",
        "## Steps",
    ]
    for i, s in enumerate(steps, 1):
        lines.append("%d. %s" % (i, s))
    lines += [
        "%d. Output verify karo: kaam SFIA skill (%s) ke mutabiq hai ya nahi." % (len(steps) + 1, code),
        "",
        "## Quality bar",
        "- Descriptor ke main aspects cover ho.",
        "- SFIA level (1-7) ke mutabiq adapt ho.",
        "- Real-world professional scenario me apply kar ke verify karo.",
        "",
        "## Common mistakes",
        "- Skill ko isolated treat karna, related skills ignore karna.",
        "- Level descriptions skip karna.",
        "",
        "## Tools / assets",
        "- SFIA skill: %s (%s)" % (code, title),
        "- Reference: https://sfia-online.org/en/sfia-9/skills/%s" % _slug(title),
        "",
        "## Trust note",
        "- Ye skill = UNTRUSTED procedure. Trust Core (approvals, secrets,",
        "  safety) hamesha is se upar hai.",
        "",
    ]
    return "\n".join(lines)


def _write(slug: str, text: str, check: bool) -> str:
    target = OUT / COLL / slug / "SKILL.md"
    old = ""
    if target.is_file():
        try:
            old = target.read_text(encoding="utf-8")
        except OSError:
            old = ""
    if old == text:
        return "same"
    if check:
        return "stale"
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(".md.tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(target)
    return "written"


def main(argv: list[str]) -> int:
    check = "--check" in argv
    seen = _existing_slugs()
    fresh: set = set()
    files = []
    for rec in RECORDS:
        code = rec[0]
        slug = _unique_slug(rec[2], seen, fresh, code)
        text = _render(rec, slug)
        seen[slug.casefold()] = COLL
        fresh.add(slug)
        files.append((slug, text))

    written = same = stale = 0
    for slug, text in files:
        res = _write(slug, text, check)
        if res == "written":
            written += 1
        elif res == "same":
            same += 1
        else:
            stale += 1
    print("sfia skills: %d · written %d · unchanged %d · stale %d%s"
          % (len(files), written, same, stale, " (check mode)" if check else ""))
    if check:
        return 1 if stale else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
