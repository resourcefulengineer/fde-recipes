# Permit Desk: go-live plan (draft)

<!--
Our delivery lead wrote this the morning after the demo. It's yours now.
Turn it into a migration and identity plan that Farhan would accept and Amal can hold
you to. The demo's setup is in exercise/demo/stack.md.
Check it with: python3 recipes.py 20 eval
-->

## Summary

The minister's office liked the demo, so we will ship it as it is, on our platform, and
harden it after launch. The permit season opens on 1 March and we will be live well
before then.

## Dependencies

The demo works end to end. No changes are needed to its dependencies for go-live. We will
scale up the containers for March volumes.

## Data residency

All data is encrypted at rest and in transit, so location doesn't matter in practice.

## Identity

We'll create accounts for the officers in our admin console, with email and password, and
send each one a welcome email. Supervisors get an extra admin flag.

## Model hosting

Keep using the hosted API for now. The data we send is anonymised before it leaves, so
residency doesn't apply. We can look at moving the model later if Sahil wants to.

## Timeline

- Week 1: production environment on our cloud account
- Week 2: go live, ASAP
- After launch: security review, TBD

## Rollback

Redeploy the previous version of the container.
