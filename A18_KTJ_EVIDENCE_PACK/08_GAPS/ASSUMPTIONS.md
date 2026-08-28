# A18 KTJ FORENSIC & CONTROL FRAMEWORK
# ASSUMPTIONS REGISTER

## Purpose

This document records assumptions that are currently used by the
A18 KTJ Shadow Control Model.

Every assumption must eventually be classified as:

- VERIFIED
- PARTIALLY VERIFIED
- UNVERIFIED
- REJECTED

## A001

Assumption:

Operational fuel control can be modelled as a chain from receipt
through issue, consumption, return, balance and write-off.

Status:

PARTIALLY VERIFIED

Evidence Required:

Authoritative internal process documentation.

## A002

Assumption:

Primary operational documents can be correlated with measurable
events such as trips, locomotive activity and fuel movement.

Status:

UNVERIFIED

Evidence Required:

Internal document and data integration specifications.

## A003

Assumption:

Fuel deviations can be classified using a combination of normative
and operational indicators.

Status:

PARTIALLY VERIFIED

Evidence Required:

Official norms and depot-specific operational data.

## A004

Assumption:

A significant deviation should trigger investigation rather than
automatic accusation of wrongdoing.

Status:

VERIFIED AS CONTROL PRINCIPLE

## A005

Assumption:

Every material deviation should have a traceable evidence chain.

Status:

CONTROL DESIGN PRINCIPLE

## A006

Assumption:

Telegram should be used as an escalation channel and not as the
primary system of record.

Status:

A18 ARCHITECTURAL PRINCIPLE

## A007

Assumption:

Historical Telegram message IDs must remain immutable once recorded.

Status:

A18 AUDIT PRINCIPLE

## A008

Assumption:

Synthetic data can validate technical detection logic but cannot
validate real operational accuracy.

Status:

VERIFIED AS METHODOLOGICAL PRINCIPLE

## A009

Assumption:

Public regulatory and industry sources can provide a preliminary
control model when internal documentation is unavailable.

Status:

PARTIALLY VERIFIED

## A010

Assumption:

The A18 KTJ model can be adapted to a specific depot after the
authoritative internal documents and data structures become available.

Status:

DESIGN ASSUMPTION

