# Versions: read them at run time, pin nothing

Read this when: any step touches a dependency, a platform file, or a package API.

## The rule

- This skill pins no version. Not in prose, not in a snippet, not in a table, not in a comment.
- Before adding a package or writing a call against it, open the package page on pub.dev and read the version at the top.
- Then open that package's changelog and the API reference for the version you found, and write the code against what they show.
- Say which version you found, and the date you read it, in the plan and in the walkthrough.
- A number you did not read today is not a version. "Latest" without a number you read is not a version either.
- If a package has not been published in years, or its own page says beta, experimental or invitation-only, say so before planning around it.

## The check, in order

1. The package page: current version, publisher, and when it was last published.
2. The changelog: every entry for the current major. Ad SDKs break their API across majors.
3. The API reference for the class you are about to call: the signature, not a README example.
4. The network's own integration guide for that version.
5. Write down what you found, with the date, before you write code.

## Signatures that move between majors

Do not trust these from memory either. Re-read them for the version you found.

- UMP consent is callback based: the consent update takes success and failure listeners and returns void, and the "can I request ads" check is async.
- The consent form helper takes a listener and shows only the forms that are required.
- The request configuration deprecates the child-directed tag in favour of an age-restricted treatment.
- App open listens through the SDK's app state notifier, not through the widget binding observer.
- The anchored adaptive banner size is a nullable future, not a value.

## Every package the route uses

Read each one separately, on the day: the controller's SDK, every mediation adapter, and every direct SDK. They are versioned independently, and Google states that a mismatch between an adapter and the SDK leads to build issues, so read the adapter's page for what it asks for.

- The controller SDK: `google_mobile_ads`, `applovin_max`, or `unity_levelplay_mediation`.
- The mediation adapters: `gma_mediation_unity`, `gma_mediation_applovin`, `gma_mediation_meta`.
- The standalone SDKs: `unity_ads_plugin`, `startapp_sdk`.
- Read a package's API reference, not its pub.dev summary line. The MAX summary lists fewer formats than its API has.
- The web route: read the network's own tag documentation, not a package.

## A package that fails the check

Say so and stop. Do not pin an older major to keep a remembered snippet working, and do not build on a package whose page says it is closed to new users.
