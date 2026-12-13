# 02 - Bicep

Three versions of the same Foundry deployment template, for learning Bicep:

- `01-standard.bicep`: baseline template.
- `02-debug.bicep`: notes on isolating errors by deploying resources one at a time.
- `03-improved.bicep`: cleaned-up version of the template.

## Run

```bash
az login
cd 02-bicep

az group create -n ai-sandbox-rg -l canadacentral

# optional: compile to an ARM template
az bicep build --file 01-standard.bicep

# deploy (swap in the template you want; change the Foundry name to your own)
az deployment group create -g ai-sandbox-rg \
  --template-file 01-standard.bicep \
  --parameters aiFoundryName=<your-unique-name>

# show outputs
az deployment group show -g ai-sandbox-rg -n 01-standard --query properties.outputs
```

`bicep_deployment.sh` contains these steps, plus cleanup.

## Clean up

```bash
az group delete -n ai-sandbox-rg --yes
az cognitiveservices account purge -l canadacentral -g ai-sandbox-rg -n <your-unique-name>
```
