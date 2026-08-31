## GitHub Repository Template for EDM-AA Projects

### How to use

When creating a new project repository, under repository template select this repository.

If you'd like to keep your current repository, then copy the yaml files under .github/workflows to the same path in your current repository. 

### Repository Setup

You must create two repository secrets in order for the GitHub actions to work. Go to Settings -> Secrets and variables -> Actions -> New Repository Secret. Create a secret named DEV_ID, with the 12 digit sandbox account ID as the value and a secret named PRD_ID with the 12 digit prod account ID as the value. 

The default branch for your repository should be named main and it is highly recommended that it has a branch protection rule that only allows approved PR's to merge to it. If you change this please change the branch definition in the workflows under the .github directory. 


### Resources

For documentation please see: https://underarmour.atlassian.net/wiki/spaces/ADVA/pages/4217765944/Rebuilding+Workflow+-+Phase+1#User-Guide

For more project seedcode examples please go to: https://github.com/underarmour/edmaa-aws-infra/tree/main/src/seedcode/phase-1
