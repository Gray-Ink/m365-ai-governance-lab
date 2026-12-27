# Microsoft product notes

Documentation review dated 2026-12-26. These notes support the seven discussion topics. No tenant was inspected. The worksheet proposes business policies for a fictional example. A product feature, an assigned entitlement and evidence that a configuration worked are three separate things.

This reference is readable offline. The optional links open Microsoft Learn when used online. The simulator makes no requests. Recheck current product terms, service plans, user assignments, roles, host support and any consumption charges before considering a real exercise. Nothing in this review authorizes purchases or tenant access.

## Access and licensing

For Microsoft 365 organizational content, Copilot respects the user's existing access. An overly broad grant can therefore matter even when a service follows permissions. Having access alone does not predict which documents will be retrieved, cited or summarized. [Microsoft Copilot data and permissions](https://learn.microsoft.com/en-us/copilot/microsoft-365/microsoft-365-copilot-privacy)

For a file-only comparison, verify that the two accounts already have the appropriate SharePoint service and site access. For any separate Copilot exercise, establish the exact experience and its work-data entitlement for each account. Microsoft documents plan-specific options including an eligible add-on route. Check underlying application rights as well. Do not infer entitlement from a chat icon. [SharePoint service description](https://learn.microsoft.com/en-us/office365/servicedescriptions/sharepoint-online-service-description/sharepoint-online-service-description) · [Copilot license options](https://learn.microsoft.com/en-us/copilot/microsoft-365/copilot-license-options)

## Labels and retention

An item sensitivity label classifies a file and can carry protection settings such as encryption. Read the configuration and rights before predicting whether the downloaded copy can be opened. A retention rule addresses preservation and disposition. Its duration, start event, workload, overlapping obligations and holds require a separate review. Neither a classification name nor a retention duration tells us who inherited the Staff grant. [Sensitivity labels](https://learn.microsoft.com/en-us/purview/sensitivity-labels) · [Retention policies and labels](https://learn.microsoft.com/en-us/purview/retention)

Licensing example for scoping only. The Purview service description lists Microsoft 365 E3 for manual sensitivity labeling and for organization-wide, location-wide or include/exclude retention policies. Recheck rights separately for automatic labeling, advanced retention features, protected clients and the specific workload. [Microsoft Purview licensing tables](https://learn.microsoft.com/en-us/office365/servicedescriptions/microsoft-365-service-descriptions/microsoft-365-tenantlevel-services-licensing-guidance/microsoft-purview-service-description)

## Copilot DLP

A proposed stricter policy could limit Copilot processing even for a user allowed to read D04. Microsoft documents that an item excluded by the label-based rule can still appear in citations. The employee's missing D04 citation in this lab models a different case, where the employee has no readable source. A blank answer alone would also be inconclusive. Pair a known control response with the rule match and an isolated synthetic marker. [Microsoft Purview DLP for Copilot](https://learn.microsoft.com/en-us/purview/dlp-microsoft365-copilot-location-learn-about)

The feature guide specifies an E5 tenant requirement for configuring the sensitivity-label condition. The service table lists qualifying plans and suites for restricting processing of files and email. Microsoft 365 E3 alone is outside that row. Prompt protection is a different entry. Confirm both the tenant prerequisite and the rights for affected users with the current documentation before any test. [Microsoft Purview service description](https://learn.microsoft.com/en-us/office365/servicedescriptions/microsoft-365-service-descriptions/microsoft-365-tenantlevel-services-licensing-guidance/microsoft-purview-service-description) · [DLP conditions and licensing](https://learn.microsoft.com/en-us/purview/dlp-microsoft365-copilot-location-learn-about)

## AI tool discovery

Defender for Cloud Apps is one option for discovering and controlling generative AI services. Determine which devices, networks and time periods the available telemetry actually represents. Discovery and enforcement are separate tests. The service is available standalone and in certain suites. Verify covered users, sensor prerequisites and licenses for the chosen enforcement path. [Manage generative AI applications](https://learn.microsoft.com/en-us/microsoft-365/copilot/manage-generative-ai-apps) · [Microsoft Defender service description](https://learn.microsoft.com/en-us/office365/servicedescriptions/microsoft-365-service-descriptions/microsoft-365-tenantlevel-services-licensing-guidance/microsoft-defender-service-description)

## Agent governance

Use an authorized inventory to identify owners and investigate gaps. Registry coverage and available management actions vary by agent and host. A decision about one agent does not automatically settle access for its connections or other components. The backup owner, regression tests and version-bound sign-off are proposed review practices. [Agent registry](https://learn.microsoft.com/en-us/microsoft-365/admin/manage/manage-shared-agents) · [Agent lifecycle actions](https://learn.microsoft.com/en-us/microsoft-365/admin/manage/agent-actions?view=o365-worldwide)

Check the organization's subscription, licenses for makers, publishers and users, applicable management roles, connector rights and possible metering separately. A registry entry is insufficient proof of any of these. [Agent management prerequisites and licensing](https://learn.microsoft.com/en-us/microsoft-365/admin/manage/agent-365-overview)
