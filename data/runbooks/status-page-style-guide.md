# Status page and incident communication guide

**Applies to:** every customer-facing update during an incident.

## Principles
1. **Plain language.** Write for customers, not engineers. Say "Some customers can't complete purchases", not "checkout-svc returning 503s".
2. **No internal names.** Never mention service names, hostnames, vendors, regions or team names.
3. **No blame and no speculation.** Don't name a cause until it's confirmed. Never blame a person, a team or a supplier.
4. **Say what customers can do.** If there's a workaround, state it.
5. **Always give the next update time,** and keep to it even if there's nothing new.

## Update cadence
- SEV1: every 30 minutes.
- SEV2: every 60 minutes.
- First update within 15 minutes of declaring the incident.

## Template: investigating
> **Investigating: Issues completing purchases**
> We're aware that some customers are seeing errors when completing a purchase. Our team is investigating. Items in your basket are saved. Next update by [time, time zone].

## Template: identified
> **Identified: Issues completing purchases**
> We've identified the cause of the errors some customers are seeing at checkout and are working on a fix. Next update by [time, time zone].

## Template: resolved
> **Resolved: Issues completing purchases**
> Purchases are working normally again as of [time, time zone]. Between [start] and [end], some customers saw errors at checkout. We're sorry for the disruption. Any orders that failed were not charged.

## Before publishing, check
- [ ] No internal service names, hostnames or vendor names.
- [ ] No unconfirmed cause.
- [ ] Impact described from the customer's point of view.
- [ ] Next update time included, with time zone.
- [ ] Approved by the incident commander for SEV1 and SEV2.
